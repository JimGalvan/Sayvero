"""Build the sample assistant's SQLite database from data/seed.sql.

The .db file is generated, not checked in — no binary in git, and the schema
is reviewable as plain SQL. Safe to re-run: seed.sql drops and recreates
every table.

    uv run python scripts/init_db.py
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "sample" / "assistant" / "data"
SEED_PATH = DATA_DIR / "seed.sql"
DB_PATH = DATA_DIR / "app.db"


def build() -> None:
    if not SEED_PATH.exists():
        sys.exit(f"Seed file not found: {SEED_PATH}")

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(SEED_PATH.read_text(encoding="utf-8"))
        conn.commit()
        tables = [
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        print(f"Built {DB_PATH}")
        for name in tables:
            count = conn.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
            print(f"  {name:<12} {count:>4} rows")
    finally:
        conn.close()


if __name__ == "__main__":
    build()
