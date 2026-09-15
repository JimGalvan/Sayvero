"""A tiny JSON-file mailbox, shared by the mock MCP server and the inject CLI.

Deliberately dumb: one JSON file with two lists. It exists so the mail features
work offline with no OAuth, while presenting the same tool surface a real mail
MCP server would (list / read / create_draft). Swap this module and the server
for a real integration and nothing upstream changes.

Paths resolve from this file's location, so the store works regardless of the
working directory the MCP subprocess is launched from.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
STORE_PATH = HERE / "mail_store.json"
SEEDS_DIR = HERE / "seeds"

Store = dict[str, list[dict[str, Any]]]


def empty_store() -> Store:
    return {"inbox": [], "drafts": []}


def load_store() -> Store:
    """Read the mailbox, seeding it from seeds/ on first use."""
    if STORE_PATH.exists():
        try:
            with STORE_PATH.open(encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            # A corrupt store shouldn't wedge the server — reseed instead.
            pass
    return reset_store()


def reset_store() -> Store:
    """Discard the mailbox and rebuild it from the seed fixtures."""
    store = empty_store()
    for seed in sorted(SEEDS_DIR.glob("*.json")):
        with seed.open(encoding="utf-8") as f:
            store["inbox"].append(json.load(f))
    save_store(store)
    return store


def save_store(store: Store) -> None:
    with STORE_PATH.open("w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)


def next_id(messages: list[dict[str, Any]], prefix: str) -> str:
    """Return the next sequential id, e.g. ``msg-1`` / ``draft-3``."""
    n = 1 + sum(1 for m in messages if str(m.get("id", "")).startswith(prefix))
    return f"{prefix}-{n}"
