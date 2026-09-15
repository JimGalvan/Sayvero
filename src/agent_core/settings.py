"""Settings, read once from the environment.

Every tunable the app has lives here rather than as a literal buried in a
module, so a deployment can be reconfigured without editing code. ``.env`` is
loaded from the project root, wherever this package happens to be imported
from.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# src/agent_core/settings.py -> src/agent_core -> src -> project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)


def _int_env(name: str, default: int) -> int:
    """Read an int from the environment, falling back if unset or malformed."""
    raw = os.environ.get(name, "")
    try:
        return int(raw)
    except ValueError:
        return default


# --- Models ----------------------------------------------------------------
# Provider strings for langchain's init_chat_model, e.g. "openai:gpt-4.1".
MODEL = os.environ.get("MODEL") or "openai:gpt-4.1"
STRONG_MODEL = os.environ.get("STRONG_MODEL") or MODEL

# --- Local services --------------------------------------------------------
MCP_MAIL_PORT = _int_env("MCP_MAIL_PORT", 5002)
LANGGRAPH_PORT = _int_env("LANGGRAPH_PORT", 2024)

MCP_MAIL_URL = f"http://127.0.0.1:{MCP_MAIL_PORT}/mcp"
LANGGRAPH_URL = f"http://127.0.0.1:{LANGGRAPH_PORT}"

# --- Feature flags ---------------------------------------------------------
# Absent keys disable features rather than crashing: the research subagent is
# only registered when search is configured, and the sandboxed agent refuses
# to start without LangSmith.
SEARCH_ENABLED = bool(os.environ.get("TAVILY_API_KEY"))
LANGSMITH_ENABLED = bool(os.environ.get("LANGSMITH_API_KEY"))
