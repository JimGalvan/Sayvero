"""Live end-to-end checks against a running agent.

These need real services and a real API key, so they skip cleanly when either
is missing — `pytest` on a fresh checkout stays green with only the offline
tests running.

    uv run python scripts/dev.py       # terminal 1
    uv run pytest -m live -v           # terminal 2

Each test isolates one capability layer, so a failure says which part broke:
connectivity, memory, skills, the database subagent, the code interpreter, the
MCP tools, or the approval gate.
"""

from __future__ import annotations

import socket

import pytest
from langgraph_sdk import get_client

from agent_core import settings

pytestmark = pytest.mark.live

ASSISTANT_ID = "agent"


def _reachable(url: str) -> bool:
    host, _, port = url.rsplit("/", 1)[-1].partition(":")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(1.0)
        return sock.connect_ex((host, int(port))) == 0


@pytest.fixture(scope="module")
def client():
    if not _reachable(settings.LANGGRAPH_URL):
        pytest.skip(
            f"No agent at {settings.LANGGRAPH_URL} — "
            "start it with `uv run python scripts/dev.py`"
        )
    return get_client(url=settings.LANGGRAPH_URL)


def _last_ai_text(messages: list) -> str:
    """Pull the text out of the final AI message, whatever shape it's in."""
    for message in reversed(messages):
        if message.get("type") != "ai":
            continue
        content = message.get("content", "")
        if isinstance(content, str):
            return content
        return "\n".join(
            block["text"] for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return ""


async def ask(client, prompt: str) -> str:
    """Run one prompt in a fresh thread and return the agent's reply."""
    thread = await client.threads.create()
    result = await client.runs.wait(
        thread["thread_id"], ASSISTANT_ID,
        input={"messages": [{"role": "user", "content": prompt}]},
    )
    return _last_ai_text(result.get("messages", []))


async def test_server_is_serving_the_graph(client):
    assistants = await client.assistants.search()
    assert any(a["graph_id"] == ASSISTANT_ID for a in assistants)


async def test_model_responds(client):
    reply = await ask(client, "Say hello back in one short sentence.")
    assert reply.strip()


async def test_memory_file_is_loaded(client):
    """AGENTS.md carries a token the agent can only know if memory loaded."""
    reply = await ask(client, "Repeat the diagnostic token from your operating "
                              "manual. It is italic text near the top.")
    assert "ASSISTANT-READY" in reply


async def test_skills_are_discoverable(client):
    reply = await ask(client, "What task playbooks or skills do you have? "
                              "List their names.")
    assert any(word in reply.lower() for word in ("quote", "territory", "report"))


async def test_analyst_queries_the_database(client):
    """A figure only obtainable from the seeded database."""
    reply = await ask(client, "How many customers are assigned to rep id 1? "
                              "Answer with the number.")
    assert "5" in reply


async def test_code_interpreter_does_exact_arithmetic(client):
    reply = await ask(client, "Use the code interpreter to compute 40 seat "
                              "licenses at $49.00 each. Give the exact total.")
    assert "1960" in reply.replace(",", "")


async def test_mcp_mail_tools_are_discovered(client):
    reply = await ask(client, "List the messages in my inbox with their senders.")
    assert "marcus" in reply.lower() or "dana" in reply.lower()


async def test_saving_a_draft_pauses_for_approval(client):
    """The gated write must interrupt, not complete unattended."""
    thread = await client.threads.create()
    run = await client.runs.create(
        thread["thread_id"], ASSISTANT_ID,
        input={"messages": [{"role": "user", "content":
            "Draft a reply to Marcus Bell saying we'll come back within 24 "
            "hours, and save it as a draft."}]},
    )
    await client.runs.join(thread["thread_id"], run["run_id"])

    state = await client.threads.get_state(thread["thread_id"])
    tasks = [t for t in state.get("tasks", []) if isinstance(t, dict)]
    assert any(t.get("interrupts") for t in tasks), (
        "expected an approval interrupt before the draft was saved"
    )
