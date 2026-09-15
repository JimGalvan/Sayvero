"""The sample assistant — local filesystem backend.

A coordinator that owns no external system itself: the database and the
mailbox each belong to a specialist subagent, so the two gated writes can only
be reached through their approval gates.

Start it with:
    uv run python scripts/dev.py
"""

from __future__ import annotations

import logging
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_quickjs import CodeInterpreterMiddleware
from subagents import build_subagents
from tools.chart import render_bar_chart, render_pie_chart
from tools.html import markdown_to_html

from agent_core import settings
from agent_core.models import strong_model

logger = logging.getLogger(__name__)

HERE = Path(__file__).resolve().parent

SYSTEM_PROMPT = (
    "You are a sales assistant for Alex Rivera, a sales rep. Follow your "
    "operating manual (loaded from your memory) and use the matching playbook "
    "from /skills/ for each task."
)

MAIL_SERVER = {"transport": "streamable-http", "url": settings.MCP_MAIL_URL}

if not settings.SEARCH_ENABLED:
    logger.info("TAVILY_API_KEY not set - research subagent disabled.")

# virtual_mode keeps writes in graph state until they're committed, so a failed
# run doesn't leave half-written files behind.
_backend = FilesystemBackend(root_dir=str(HERE), virtual_mode=True)


async def _discover_mail_tools() -> list:
    """Fetch the mail tools, or return [] if the server isn't running.

    A missing mail server degrades the assistant instead of breaking it: the
    inbox subagent is simply not registered.
    """
    try:
        client = MultiServerMCPClient({"mail": MAIL_SERVER})
        return await client.get_tools()
    except Exception as exc:
        logger.warning(
            "Mail MCP server unreachable at %s (%s) - inbox features disabled. "
            "Start it with: uv run python scripts/dev.py",
            settings.MCP_MAIL_URL, exc,
        )
        return []


async def make_graph():
    mail_tools = await _discover_mail_tools()
    return create_deep_agent(
        model=strong_model,
        tools=[markdown_to_html, render_pie_chart, render_bar_chart] + mail_tools,
        system_prompt=SYSTEM_PROMPT,
        subagents=build_subagents(
            _backend,
            enable_search=settings.SEARCH_ENABLED,
            mail_tools=mail_tools,
        ),
        skills=["/skills"],
        memory=["/AGENTS.md"],
        backend=_backend,
        middleware=[CodeInterpreterMiddleware()],
        name="sample-assistant",
    ).with_config({"recursion_limit": 50})
