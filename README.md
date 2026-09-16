# ai-app

A template for building deep agents on the LangChain stack — `deepagents`,
LangGraph, and LangChain — with a working sample app you can run, read, and
then replace.

## Quick start

```bash
uv sync
uv run python scripts/setup.py
```

`setup.py` creates `.env`, builds the sample database, registers the Jupyter
kernel, and runs the setup check. Add your `OPENAI_API_KEY` to `.env`, then:

```bash
uv run python scripts/dev.py
```

That starts the mock mail MCP server and the LangGraph dev server, then opens
LangGraph Studio. Stop both with Ctrl-C.

Re-run `scripts/setup.py` any time — every step is idempotent.

## Layout

```
src/agent_core/      shared core: model setup and settings
scripts/             setup, init_db, doctor, dev launcher, install_kernel
notebooks/           async agent notebook
sample/hello/        the smallest agent that runs
sample/assistant/    the full reference app
```

`sample/` is **deletable**. `agent_core` never imports from it, so once you've
read what you need, `rm -rf sample/` leaves a working core to build on.

## Configuration

Everything is set in `.env`; nothing is hardcoded in a module.

| Variable | Purpose |
|---|---|
| `MODEL` | Workhorse model, e.g. `openai:gpt-4.1` |
| `STRONG_MODEL` | Reasoning model — planning, review. Defaults to `MODEL` |
| `OPENAI_API_KEY` | Required for the default provider |
| `LANGSMITH_API_KEY` | Optional for tracing; **required** for the sandboxed agent |
| `TAVILY_API_KEY` | Optional; absent means the research subagent isn't registered |
| `MCP_MAIL_PORT` | Mock mail server port (default 5002) |
| `LANGGRAPH_PORT` | Dev server port (default 2024) |

Switching providers is an env change, not a code change:

```bash
MODEL=anthropic:claude-sonnet-4-6    # langchain-anthropic is already installed
MODEL=ollama:qwen2.5:7b              # needs `uv add langchain-ollama`
```

Missing optional keys disable features rather than crashing. `doctor.py` tells
you which ones are off.

## The sample app

A sales assistant that coordinates four specialists. It owns no external system
itself — the database and the mailbox each belong to a subagent, so the two
gated writes can only be reached through their approval gates.

| Subagent | Owns | Gated write |
|---|---|---|
| `analyst` | the database | `add_customer` |
| `inbox` | the mailbox (MCP) | `mail_create_draft` |
| `reviewer` | quote arithmetic | — |
| `researcher` | web search | — (confined to `/research/**`) |

Patterns worth copying:

- **Trust boundaries in tools, not prompts** — `tools/sql.py` opens a read-only
  connection *and* validates the statement, so model-generated SQL can't write
  even if the prompt is subverted.
- **Gated writes on specialists** — the general-purpose subagent inherits the
  main agent's tools, so a gated tool placed there could be reached ungated
  through delegation. Both gated tools live on specialists instead.
- **Self-bootstrapping memory** — the analyst discovers the schema once with
  `introspect_schema` and writes it into its own `AGENTS.md`.
- **Filesystem permissions** — the researcher handles untrusted web text and is
  confined to a scratch folder, so it can't write anywhere that gets read back
  as instructions.
- **Graceful degradation** — no mail server, no search key, no LangSmith: each
  disables one feature and logs why.

### Swapping in your own domain

1. Replace `sample/assistant/data/seed.sql` and re-run `scripts/init_db.py`.
   Nothing hardcodes the table names — the analyst rediscovers the schema.
2. Rewrite `AGENTS.md` (the operating manual) and the files under `skills/`.
3. Adjust `REP_ID` in `tools/sql.py` and the subagent roster in `subagents.py`.

### The sandboxed variant

`agent_sandbox.py` runs the same agent with its entire filesystem inside a
per-thread LangSmith sandbox, seeded from local disk at creation. There's no
local filesystem route at runtime, so an untrusted execution result has nothing
to bridge back to.

```bash
uv run python scripts/dev.py --sandbox      # needs LANGSMITH_API_KEY
```

## Notebooks

```bash
uv run jupyter lab
```

Open [notebooks/agent.ipynb](notebooks/agent.ipynb) and select the **ai-app (async)**
kernel. `await` works at the top level, and the agent is driven with `ainvoke`
and `astream`.

That kernel exists because of a Windows-specific problem. ipykernel forces a
`WindowsSelectorEventLoopPolicy` at startup, and a Selector loop cannot spawn
subprocesses — so any async tool that shells out dies with
`NotImplementedError`. [pw_kernel.py](pw_kernel.py) installs a *subclass* of
`WindowsProactorEventLoopPolicy`, which slips past ipykernel's
`type(policy) is ...` check and survives. The notebook's one tool spawns a
subprocess, so running it confirms the loop is the right one.

On the stock `python3` kernel the same cell raises `NotImplementedError`. That
contrast is the quickest way to tell which kernel is actually attached.

### Running from PyCharm

PyCharm starts its own Jupyter server and needs the `notebook` package — not
just `jupyterlab`. It also can't install it for you, because a uv-created venv
has no `pip`. Both live in the `dev` dependency group, which **plain `uv sync`
installs by default** (a PEP 735 group, not an extra — an extra would need
`--extra dev` and get silently skipped).

Point PyCharm at `.venv\Scripts\python.exe` as the project interpreter and
pick the **ai-app (async)** kernel in the notebook's kernel selector. The
kernelspec is installed under the venv's `share/jupyter/kernels/`, so a server
launched from that interpreter discovers it the same way the CLI does:

```bash
uv run jupyter kernelspec list
```

If PyCharm attaches the stock `python3` kernel instead, the async tool in cell 1
will raise `NotImplementedError` when called. To check which loop you got
without running the agent:

```python
import asyncio; print(type(asyncio.get_event_loop_policy()).__name__)
```

`_ProactorPolicy` is the right one. `WindowsSelectorEventLoopPolicy` means the
wrong kernel is attached — switch kernels, or run `uv run jupyter lab` yourself
and have PyCharm connect to that server by URL.

## Tests

```bash
uv run pytest                 # offline: no API key, no server needed
uv run pytest -m live -v      # end-to-end, needs `dev.py` running + a real key
```

The offline suite covers the parts where a bug is a security bug: the SQL trust
boundary, the chart tool's write path, and the HTML sanitizer. The live suite
isolates one capability per test — connectivity, memory, skills, the database
subagent, the code interpreter, MCP discovery, the approval gate — so a failure
says which layer broke. Live tests skip cleanly when the server isn't running.

## Troubleshooting

Run `uv run python scripts/doctor.py` first — it checks the interpreter, the
virtualenv, that declared dependencies actually import, that `.env` covers what
`.env.example` declares (including placeholder values that look set but aren't),
and that the database is built.

| Symptom | Fix |
|---|---|
| `langgraph` not found | `uv sync`, or prefix with `uv run` |
| PyCharm can't start Jupyter | `uv sync` — it needs `notebook` and `pip`, both in the `dev` group |
| `No module named 'src'` | An IDE auto-import added a `src.` prefix. Use `agent_core...`; `uv run pytest` catches it |
| Inbox features missing | Mail server didn't start — run `uv run python sample/assistant/mcp/server.py` to see the error |
| Port already in use | Change `MCP_MAIL_PORT` / `LANGGRAPH_PORT` in `.env` |
| Sandbox agent won't run | Set `LANGSMITH_API_KEY` |

## Attribution

The architecture here follows patterns from LangChain Academy's
[Deep Agents](https://academy.langchain.com/courses/foundation-introduction-to-deepagents)
course. The code is an independent implementation written for this template.
