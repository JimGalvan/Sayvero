# ai-app

A template for building deep agents on the LangChain stack (`deepagents`,
LangGraph, LangChain), with a sample app to read and then replace.

## Quick start

```bash
uv sync
uv run python scripts/setup.py     # .env, database, jupyter kernel, checks
# add OPENAI_API_KEY to .env
uv run python scripts/dev.py       # mail MCP server + LangGraph dev server
```

Both scripts are idempotent. `uv run python scripts/doctor.py` diagnoses setup.

## Layout

```
src/agent_core/      model setup and settings
scripts/             setup, init_db, doctor, dev, install_kernel
docker/              container image for sandboxed Claude Code instances
notebooks/           async agent notebook
sample/hello/        smallest agent that runs
sample/assistant/    full reference app
```

`sample/` is deletable: `agent_core` never imports from it.

## Configuration

All in `.env`.

| Variable | |
|---|---|
| `MODEL` | workhorse model, e.g. `openai:gpt-4.1` |
| `STRONG_MODEL` | planning and review; defaults to `MODEL` |
| `OPENAI_API_KEY` | required for the default provider |
| `LANGSMITH_API_KEY` | optional for tracing, required for `--sandbox` |
| `TAVILY_API_KEY` | optional; absent disables the research subagent |
| `MCP_MAIL_PORT` / `LANGGRAPH_PORT` | 5002 / 2024 |

Changing provider is an env change, not a code change:
`MODEL=anthropic:claude-sonnet-4-6`. Missing optional keys disable a feature
rather than crashing.

## The sample app

A sales assistant coordinating four specialists. It owns no external system
itself, so both gated writes are only reachable through an approval gate.

| Subagent | Owns | Gated write |
|---|---|---|
| `analyst` | database | `add_customer` |
| `inbox` | mailbox (MCP) | `mail_create_draft` |
| `reviewer` | quote arithmetic | |
| `researcher` | web search, confined to `/research/**` | |

Patterns worth copying: trust boundaries enforced in tools rather than prompts
([tools/sql.py](sample/assistant/tools/sql.py) opens a read-only connection
*and* validates the statement); gated writes kept on specialists so delegation
can't reach them ungated; memory the analyst bootstraps itself from
`introspect_schema`; filesystem permissions confining the subagent that handles
untrusted web text.

To swap in your own domain: replace `data/seed.sql` and re-run `init_db.py`,
rewrite `AGENTS.md` and `skills/`, then adjust `REP_ID` in `tools/sql.py` and
the roster in `subagents.py`. Nothing hardcodes the table names.

`agent_sandbox.py` is the same agent with its whole filesystem inside a
per-thread LangSmith sandbox: `scripts/dev.py --sandbox`.

## Agent sandbox

A container image for running a Claude Code instance against one worktree, so it
can work unattended without reaching anything on the host but that worktree:

```bash
docker build -f docker/Dockerfile -t ai-app-agent .
git worktree add -b feature-x ../ai-app-worktrees/feature-x
docker run --rm -it -v "$PWD/../ai-app-worktrees/feature-x:/workspace"   -v "$PWD/.git:/repo/.git" -v ai-app-claude-auth:/claude-auth   --env-file .env -p 2024:2024 -p 5002:5002 ai-app-agent
```

[docs/agent-sandbox.md](docs/agent-sandbox.md) covers what is mounted, how the
worktree's git links are made to resolve in the container, credential
persistence, ngrok, and the risks that remain.

## Notebooks

```bash
uv run jupyter lab
```

Open [notebooks/agent.ipynb](notebooks/agent.ipynb) and select the
**ai-app (async)** kernel. It launches via [pw_kernel.py](pw_kernel.py) so
top-level `await` can spawn subprocesses on Windows; the stock `python3` kernel
raises `NotImplementedError` instead. To check which one you got:

```python
import asyncio; print(type(asyncio.get_event_loop_policy()).__name__)
```

`_ProactorPolicy` is correct. In PyCharm, set the interpreter to
`.venv\Scripts\python.exe` and pick that kernel.

## Tests

```bash
uv run pytest              # offline: no API key or server needed
uv run pytest -m live -v   # end-to-end: needs dev.py running and a real key
```

Offline tests cover the places where a bug is a security bug: the SQL trust
boundary, the chart tool's write path, the HTML sanitizer. Live tests isolate
one capability each and skip when the server isn't running.

## Troubleshooting

Start with `uv run python scripts/doctor.py`.

| Symptom | Fix |
|---|---|
| `langgraph` not found | `uv sync`, or prefix with `uv run` |
| PyCharm can't start Jupyter | `uv sync`; it needs `notebook` and `pip` |
| `No module named 'src'` | IDE auto-import added a `src.` prefix; use `agent_core...` |
| Inbox features missing | Run `sample/assistant/mcp/server.py` directly to see why |
| Port already in use | Change `MCP_MAIL_PORT` / `LANGGRAPH_PORT` |
| Sandbox agent won't run | Set `LANGSMITH_API_KEY` |

## Attribution

The architecture follows patterns from LangChain Academy's
[Deep Agents](https://academy.langchain.com/courses/foundation-introduction-to-deepagents)
course; the code is an independent implementation.
