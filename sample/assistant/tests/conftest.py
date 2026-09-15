"""Test configuration.

Puts the assistant package root on sys.path so tests import its modules the
same way the agent does (`from tools.sql import ...`), matching how
`langgraph dev` runs them from that directory.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ASSISTANT = Path(__file__).resolve().parents[1]
ROOT = ASSISTANT.parents[1]

for path in (str(ASSISTANT), str(ASSISTANT / "mcp")):
    if path not in sys.path:
        sys.path.insert(0, path)


@pytest.fixture(scope="session", autouse=True)
def database() -> Path:
    """Guarantee the sample database exists before any test touches it."""
    db = ASSISTANT / "data" / "app.db"
    if not db.exists():
        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "init_db.py")], check=True
        )
    return db
