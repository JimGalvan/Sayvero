"""The sample assistant — sandboxed variant.

Same agent, different filesystem. The entire filesystem (skills, memory, and
anything the agent writes or runs) lives in a per-thread LangSmith sandbox,
seeded once from local disk when the sandbox is created. There is no local
filesystem route the agent can read or write at runtime, so an untrusted
execution result has nothing to bridge back to.

Charts get no dedicated tool here: the agent writes a Python script and runs
it with `execute`, which the sandbox backend adds automatically.

Needs LANGSMITH_API_KEY. Start it with:
    uv run python scripts/dev.py --sandbox
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends import StateBackend
from deepagents.backends.langsmith import LangSmithSandbox
from langchain_core.runnables import RunnableConfig
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_quickjs import CodeInterpreterMiddleware
from langgraph_sdk.runtime import ServerRuntime
from subagents import build_subagents
from tools.html import markdown_to_html

from agent_core import settings
from agent_core.models import strong_model

logger = logging.getLogger(__name__)

HERE = Path(__file__).resolve().parent

SYSTEM_PROMPT = (
    "You are a sales assistant for Alex Rivera, a sales rep. Follow your "
    "operating manual (loaded from your memory) and use the matching playbook "
    "from /skills/ for each task.\n\n"
    "Your entire filesystem — skills, memory, and anything you write — lives "
    "inside an isolated sandbox; there is no separate local filesystem. To "
    "produce a chart, write a Python script with write_file and run it with "
    "execute (e.g. `pip install matplotlib && python3 <script>`), saving the "
    "image under /outputs/."
)

MAIL_SERVER = {"transport": "streamable-http", "url": settings.MCP_MAIL_URL}

# Bound the cost of a sandbox someone walked away from. The server default for
# deleting a stopped sandbox (~14 days) is far longer than this needs.
_IDLE_TTL_SECONDS = 600
_DELETE_AFTER_STOP_SECONDS = 3600
_LOOKUP_TIMEOUT = 15


def _lookup_or_create(name: str) -> tuple:
    """Return (sandbox, freshly_created) for a thread-scoped sandbox.

    Reuses a ready sandbox, restarts a stopped one, waits out a transitional
    one, or creates a new one — so a thread's follow-up turns land in the same
    sandbox as its first.
    """
    from langsmith.sandbox import SandboxClient

    client = SandboxClient()

    def _find():
        return next((s for s in client.list_sandboxes() if s.name == name), None)

    existing = _find()
    if existing is not None:
        status = getattr(existing, "status", "ready")
        if status == "ready":
            logger.info("Reusing sandbox %s", name)
            return existing, False
        try:
            if status == "stopped":
                logger.info("Restarting stopped sandbox %s", name)
                return client.start_sandbox(name, timeout=_LOOKUP_TIMEOUT), False
            logger.info("Waiting for sandbox %s (status: %s)", name, status)
            return client.wait_for_sandbox(name, timeout=_LOOKUP_TIMEOUT), False
        except Exception as exc:
            raise RuntimeError(
                "Sandbox is not available — please try again in a moment."
            ) from exc

    try:
        sandbox = client.create_sandbox(
            name=name,
            idle_ttl_seconds=_IDLE_TTL_SECONDS,
            delete_after_stop_seconds=_DELETE_AFTER_STOP_SECONDS,
        )
        logger.info("Created sandbox %s", name)
        return sandbox, True
    except Exception:
        # Another thread may have created it between the list and the create.
        raced = _find()
        if raced is not None:
            logger.info("Reusing sandbox %s (race recovery)", name)
            return raced, False
        raise


def _seed_skills_and_memory(backend: LangSmithSandbox) -> None:
    """Upload /skills and /AGENTS.md from local disk into a fresh sandbox."""
    files: list[tuple[str, bytes]] = [("/AGENTS.md", (HERE / "AGENTS.md").read_bytes())]

    for source, prefix in ((HERE / "skills", "/skills"), (HERE / "agents", "/agents")):
        if not source.is_dir():
            continue
        for path in source.rglob("*"):
            if path.is_file():
                files.append((f"{prefix}/{path.relative_to(source).as_posix()}",
                              path.read_bytes()))

    for (path, _), result in zip(files, backend.upload_files(files)):
        if result.error:
            logger.warning("Failed to seed %s into sandbox: %s", path, result.error)


async def _sandbox_backend_for_thread(thread_id: str) -> LangSmithSandbox:
    """Look up (or create) this thread's sandbox, seeding it if it's new."""
    sandbox, freshly_created = await asyncio.to_thread(
        _lookup_or_create, f"thread-{thread_id}"
    )
    backend = LangSmithSandbox(sandbox)
    if freshly_created:
        await asyncio.to_thread(_seed_skills_and_memory, backend)
    return backend


# The factory takes ServerRuntime so it can tell an actual run
# (execution_runtime is set) from an introspection call — get_schema, get_graph,
# assistants.read. Introspection gets an in-memory backend: same graph shape, no
# sandbox spun up, no filesystem access at all. Real runs get a sandbox scoped
# to their thread.
@contextlib.asynccontextmanager
async def make_graph(config: RunnableConfig, runtime: ServerRuntime):
    if runtime.execution_runtime:
        if not settings.LANGSMITH_ENABLED:
            raise RuntimeError(
                "The sandboxed agent needs LANGSMITH_API_KEY set in .env. "
                "Use sample/assistant/agent.py for the local-filesystem variant."
            )
        thread_id = config.get("configurable", {}).get("thread_id")
        backend = await _sandbox_backend_for_thread(thread_id)
    else:
        backend = StateBackend()

    try:
        client = MultiServerMCPClient({"mail": MAIL_SERVER})
        mail_tools = await client.get_tools()
    except Exception as exc:
        logger.warning("Mail MCP server unreachable (%s) - inbox disabled.", exc)
        mail_tools = []

    yield create_deep_agent(
        model=strong_model,
        tools=[markdown_to_html] + mail_tools,
        system_prompt=SYSTEM_PROMPT,
        subagents=build_subagents(
            backend,
            enable_search=settings.SEARCH_ENABLED,
            mail_tools=mail_tools,
        ),
        skills=["/skills"],
        memory=["/AGENTS.md"],
        backend=backend,
        middleware=[CodeInterpreterMiddleware(ptc=["execute", "write_file"])],
        name="sample-assistant-sandboxed",
    ).with_config({"recursion_limit": 50})
