"""Database tools, with the trust boundary enforced in the tool, not the prompt.

Model-generated SQL is untrusted input. Three tools, three different levels of
access:

* ``query_db``          — reads only. The connection is opened in SQLite
  read-only URI mode *and* the statement is validated, so neither a creative
  query nor a prompt injection can mutate the database.
* ``introspect_schema`` — returns the DDL, so the analyst can learn the schema
  once and record it in its own memory.
* ``add_customer``      — the single write path: a parameterized INSERT into
  one table, with the owning rep fixed server-side. It is gated by a
  human-in-the-loop approval (wired up in subagents.py), so no row is written
  without an explicit yes.

Defense in depth is deliberate here: the read-only connection alone would be
enough, but the statement check means a misconfiguration doesn't silently
become a write primitive.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from langchain_core.tools import tool

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "app.db"

# Read-only URI: SQLite itself refuses writes on this connection.
_RO_URI = f"file:{DB_PATH.as_posix()}?mode=ro"

# Whose book of business this assistant works. Fixed here rather than taken
# from the model, so no prompt can reassign a customer to another rep.
REP_ID = 1

# Cap on rows returned, so one broad SELECT can't flood the context window.
MAX_ROWS = 200

# Rejected outright in a read query — belt and braces on top of the read-only
# connection.
_FORBIDDEN = frozenset({
    "insert", "update", "delete", "drop", "alter", "create", "replace",
    "truncate", "attach", "detach", "pragma", "vacuum", "reindex",
})


def _connect_ro() -> sqlite3.Connection:
    conn = sqlite3.connect(_RO_URI, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _reject(sql: str) -> str | None:
    """Return a rejection reason for ``sql``, or None if it's an allowed read."""
    stripped = sql.strip().rstrip(";").strip()
    if not stripped:
        return "Empty query."
    lowered = stripped.lower()
    if not lowered.startswith(("select", "with")):
        return "Only SELECT queries are allowed."
    if ";" in stripped:
        return "Only a single statement is allowed."
    # Tokenize so a column named e.g. "created_at" can't trip the "create" check.
    tokens = set(lowered.replace("(", " ").replace(")", " ").replace(",", " ").split())
    hit = tokens & _FORBIDDEN
    if hit:
        return f"Query contains a forbidden keyword: {sorted(hit)[0]}."
    return None


@tool
def query_db(sql: str) -> str:
    """Run a read-only SQL SELECT against the application database.

    Returns a JSON array of row objects. Only a single SELECT (or WITH) is
    permitted; anything that would modify data is rejected. Use this for every
    lookup: customer records, product prices, order history, revenue metrics.
    At most 200 rows come back, so aggregate in SQL rather than pulling raw
    rows and summing them yourself.
    """
    reason = _reject(sql)
    if reason:
        return json.dumps({"error": reason})

    statement = sql.strip().rstrip(";").strip()
    try:
        conn = _connect_ro()
    except sqlite3.Error as exc:
        return json.dumps({"error": f"Cannot open database: {exc}"})

    try:
        rows = [dict(r) for r in conn.execute(statement).fetchmany(MAX_ROWS)]
        payload: dict = {"rows": rows, "row_count": len(rows)}
        if len(rows) == MAX_ROWS:
            payload["truncated"] = f"Stopped at {MAX_ROWS} rows. Aggregate in SQL."
        return json.dumps(payload, default=str)
    except sqlite3.Error as exc:
        return json.dumps({"error": f"SQL error: {exc}"})
    finally:
        conn.close()


@tool
def introspect_schema() -> str:
    """Return the full database schema (the CREATE statement for every table).

    Call this once to learn the schema, then write it into your memory so you
    don't rediscover it on every task.
    """
    try:
        conn = _connect_ro()
    except sqlite3.Error as exc:
        return f"Cannot open database: {exc}"

    try:
        rows = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        return "\n\n".join(r["sql"] for r in rows if r["sql"])
    finally:
        conn.close()


@tool
def add_customer(
    name: str,
    email: str,
    company: str = "",
    city: str = "",
    country: str = "",
    plan: str = "starter",
) -> str:
    """Add a NEW customer, assigned to the current sales rep.

    Use only after checking the customer isn't already in the system (search by
    email first). A human approves this write before it runs. Returns the new
    customer id on success.
    """
    if not name.strip():
        return json.dumps({"error": "A name is required."})
    if "@" not in email or "." not in email.split("@")[-1]:
        return json.dumps({"error": "A valid email is required."})

    conn = sqlite3.connect(DB_PATH)
    try:
        existing = conn.execute(
            "SELECT id FROM customers WHERE lower(email) = lower(?)", (email,)
        ).fetchone()
        if existing:
            return json.dumps(
                {"error": f"Customer with email {email} already exists (id {existing[0]})."}
            )

        # Parameterized, single table, rep_id forced server-side.
        cursor = conn.execute(
            """
            INSERT INTO customers (name, email, company, city, country, plan,
                                   signup_date, rep_id)
            VALUES (?, ?, ?, ?, ?, ?, date('now'), ?)
            """,
            (name, email, company or None, city or None, country or None,
             plan or "starter", REP_ID),
        )
        conn.commit()
        return json.dumps(
            {"status": "created", "customer_id": cursor.lastrowid,
             "name": name, "email": email}
        )
    except sqlite3.Error as exc:
        return json.dumps({"error": f"SQL error: {exc}"})
    finally:
        conn.close()
