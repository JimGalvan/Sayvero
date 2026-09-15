"""Tests for the mock mail store backing the MCP server.

The MCP tools are thin wrappers over these functions, so testing the store
covers their behaviour without needing the server running.
"""

from __future__ import annotations

import json

import pytest
import store as mail_store


@pytest.fixture
def mailbox(tmp_path, monkeypatch):
    """Point the store at a temp file so tests never touch the real mailbox."""
    monkeypatch.setattr(mail_store, "STORE_PATH", tmp_path / "mail_store.json")
    return mail_store


def test_first_load_seeds_from_fixtures(mailbox):
    store = mailbox.load_store()
    assert len(store["inbox"]) >= 1
    assert store["drafts"] == []
    assert all("id" in m and "body" in m for m in store["inbox"])


def test_corrupt_store_reseeds_instead_of_raising(mailbox):
    mailbox.STORE_PATH.write_text("{not json", encoding="utf-8")
    store = mailbox.load_store()
    assert len(store["inbox"]) >= 1


def test_saved_drafts_persist(mailbox):
    store = mailbox.load_store()
    store["drafts"].append({"id": "draft-1", "to": "a@b.co",
                            "subject": "Hi", "body": "Hello"})
    mailbox.save_store(store)

    reloaded = mailbox.load_store()
    assert len(reloaded["drafts"]) == 1
    assert reloaded["drafts"][0]["to"] == "a@b.co"


def test_reset_discards_drafts(mailbox):
    store = mailbox.load_store()
    store["drafts"].append({"id": "draft-1", "to": "a@b.co",
                            "subject": "x", "body": "y"})
    mailbox.save_store(store)

    assert mailbox.reset_store()["drafts"] == []


def test_ids_increment_per_prefix(mailbox):
    drafts: list[dict] = []
    for expected in ("draft-1", "draft-2", "draft-3"):
        new_id = mailbox.next_id(drafts, "draft")
        assert new_id == expected
        drafts.append({"id": new_id})


def test_seed_fixtures_are_valid_json():
    seeds = list(mail_store.SEEDS_DIR.glob("*.json"))
    assert seeds, "no seed fixtures found"
    for seed in seeds:
        message = json.loads(seed.read_text(encoding="utf-8"))
        assert {"id", "from", "subject", "body"} <= message.keys()
