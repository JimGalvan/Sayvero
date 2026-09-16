"""The chat models every agent shares.

Two models, chosen by environment variable rather than by editing this file:

    MODEL         the workhorse — subagents, routine tool calls
    STRONG_MODEL  the reasoner — planning, review, anything that needs care

Set them in ``.env`` using any provider string ``init_chat_model`` accepts::

    MODEL=openai:gpt-4.1
    MODEL=anthropic:claude-sonnet-4-6
    MODEL=ollama:qwen2.5:7b          # needs `uv add langchain-ollama`

``langchain-openai`` and ``langchain-anthropic`` are installed by default; any
other provider needs its integration package added first.
"""

from __future__ import annotations

from langchain.chat_models import init_chat_model

from agent_core import settings

# Bounded so a hung provider surfaces as an error instead of a stalled run.
model = init_chat_model(settings.MODEL, timeout=60, max_retries=2)

# Longer timeout: reasoning-heavy calls legitimately take longer.
strong_model = init_chat_model(settings.STRONG_MODEL, timeout=120, max_retries=2)

__all__ = ["model", "strong_model"]
