# Agent sandbox

A container where a Claude Code instance can work on its own branch without
reaching anything on the host except that branch's worktree.

The image carries Python, the locked dependencies, Node, the Claude Code CLI,
and ngrok. Nothing is installed on the host but Docker.

## Build

```bash
docker build -f docker/Dockerfile -t ai-app-agent .
```

`.dockerignore` narrows the build context to `pyproject.toml`, `uv.lock`, and
`docker/`, so the build never sees `.env`, `.git`, or `.venv`.

## Run

Make a worktree — by hand, or with Claude Code's own worktree tooling — and
mount it:

```bash
git worktree add -b feature-x ../ai-app-worktrees/feature-x

docker run --rm -it \
  -v "C:/git/ai-app-worktrees/feature-x:/workspace" \
  -v "C:/git/ai-app/.git:/repo/.git" \
  -v ai-app-claude-auth:/claude-auth \
  --env-file .env \
  -p 2024:2024 -p 5002:5002 \
  ai-app-agent
```

That drops you into Claude with the worktree as its cwd. `--rm` means the
container is gone on exit; the branch and its commits are not. For an
unattended run, replace nothing but the command:

```bash
docker run --rm ... ai-app-agent claude -p "your task here"
```

Use `bash` instead for a plain shell. A second agent needs a second worktree and
different host ports (`-p 2025:2024`); the two containers share nothing but the
git object store.

`--env-file .env` reads the *repo's* `.env`, so a fresh worktree needs no copy
of it. If a worktree does have its own `.env`, that one wins —
`agent_core.settings` loads it with `override=True`.

## Inside the container

Dependencies live in `/opt/venv`, outside the mount, and that venv is already on
`PATH` — so drop the `uv run` prefix the host instructions use:

```bash
python scripts/init_db.py     # the worktree's database is not checked in
python scripts/dev.py         # LangGraph on 2024, mail MCP on 5002
pytest
```

`PYTHONPATH=/workspace/src` makes `agent_core` importable without installing the
project, so an edit to `src/` takes effect immediately.

If a `uv.lock` change lands in the worktree, the entrypoint syncs `/opt/venv` on
the next container start rather than making you rebuild.

## The boundary

| Path | Mount | Why |
|---|---|---|
| `/workspace` | the worktree, read-write | the unit of work |
| `/repo/.git` | the repo's git directory, read-write | commits need the object store and refs |
| `/claude-auth` | named volume `ai-app-claude-auth` | the Claude credential, `chmod 600` |

Everything else is container-local and dies with the container: `/tmp`, caches,
anything downloaded. The agent runs as uid 1000 (`agent`), not root.

### Why the worktree needs help

A linked worktree's `.git` is a file holding an absolute host path
(`C:/git/ai-app/.git/worktrees/feature-x`), which means nothing inside a Linux
container. Rewriting it would fix the container and break the host, and
`git worktree repair` does exactly that. So the entrypoint names the admin
directory through the environment instead:

```
GIT_DIR=/repo/.git/worktrees/feature-x
GIT_WORK_TREE=/workspace
```

It writes the same two lines to `~/.git-env`, which `.bashrc` sources, so
`docker exec -it <container> bash` gets them too. The host's files are never
touched, and git works on both sides at once.

## Authentication

Two options, in the order the entrypoint tries them:

1. **Interactive login.** Log in once; a background loop copies the credential
   to the `ai-app-claude-auth` volume whenever it changes, and later containers
   restore it and skip onboarding. Delete the volume to force a fresh login.
2. **`ANTHROPIC_API_KEY`** in `.env`, which needs no volume at all and is the
   better fit for unattended runs.

## ngrok

Installed from ngrok's own apt repository. It needs an authtoken, which
`--env-file .env` can carry as `NGROK_AUTHTOKEN`:

```bash
ngrok config add-authtoken "$NGROK_AUTHTOKEN"
ngrok http 2024
```

Publish `-p 4040:4040` as well to reach the request inspector from the host.

## Permissions

`docker/settings.json` sets `defaultMode: bypassPermissions` — the container is
the boundary, so a second prompt-level boundary inside it buys little and stops
the agent from finishing a long task unattended. That trade only holds while the
mounts stay as narrow as they are above. Remove that setting if you widen them.

## Residual risks

- **`/repo/.git` is writable**, so a destructive git operation is possible. The
  remote is the backstop.
- **`.env` is readable** by the agent, as it must be for the app to run.
- **Outbound network is unrestricted.** With `bypassPermissions` on, untrusted
  text the agent reads (web results, mail fixtures) reaches a shell that can
  make requests. `--network none` is an option for tasks that need no model API,
  which is to say almost none of them.
- **ngrok creates an inbound path.** While a tunnel is up, whatever it fronts is
  reachable by anyone with the URL.
- **A host worktree is not a boundary on its own.** Mounting it is what bounds
  the agent; running the same agent on the host with permissions bypassed does
  not.

## Relationship to `agent_sandbox.py`

Different layers, similar name. `sample/assistant/agent_sandbox.py` puts the
*agent's own filesystem tools* inside a LangSmith sandbox at runtime. This
container puts the *Claude Code instance editing the repo* inside a sandbox at
development time. They compose; neither implies the other.
