"""Unit tests for the tools.

These run offline: no API key, no model call, no running server. They cover the
parts where a bug is a security bug — the SQL trust boundary, the chart tool's
write path, and the HTML sanitizer.
"""

from __future__ import annotations

import json

import pytest
from tools.chart import OUTPUTS_DIR, render_bar_chart, render_pie_chart
from tools.html import markdown_to_html
from tools.sql import add_customer, introspect_schema, query_db


def call(tool, **kwargs):
    """Invoke a LangChain tool and return its raw result."""
    return tool.invoke(kwargs)


def rows(result: str) -> list[dict]:
    payload = json.loads(result)
    assert "error" not in payload, payload
    return payload["rows"]


# --- query_db: the read path ------------------------------------------------

def test_select_returns_rows():
    result = rows(call(query_db, sql="SELECT name FROM products ORDER BY id LIMIT 3"))
    assert len(result) == 3
    assert result[0]["name"] == "Seat License"


def test_aggregate_matches_known_total():
    result = rows(call(query_db, sql="""
        SELECT round(sum(oi.quantity * oi.unit_price), 2) AS revenue
        FROM order_items oi JOIN orders o ON o.id = oi.order_id
        WHERE o.status = 'paid'
    """))
    assert result[0]["revenue"] == 43477.0


def test_with_clause_is_allowed():
    result = rows(call(query_db, sql=
        "WITH top AS (SELECT * FROM products ORDER BY unit_price DESC LIMIT 2) "
        "SELECT sku FROM top"
    ))
    assert [r["sku"] for r in result] == ["ONB-ENT", "TRN-WKS"]


@pytest.mark.parametrize("sql", [
    "INSERT INTO customers (name, email) VALUES ('x', 'x@y.z')",
    "UPDATE products SET unit_price = 0",
    "DELETE FROM orders",
    "DROP TABLE customers",
    "PRAGMA journal_mode = WAL",
    "SELECT 1; DROP TABLE customers",
    "",
])
def test_write_attempts_are_rejected(sql):
    payload = json.loads(call(query_db, sql=sql))
    assert "error" in payload, f"should have been rejected: {sql!r}"


def test_rejection_leaves_data_intact():
    call(query_db, sql="DELETE FROM orders")
    remaining = rows(call(query_db, sql="SELECT count(*) AS n FROM orders"))
    assert remaining[0]["n"] == 18


def test_column_name_containing_keyword_is_not_rejected():
    """`created_at`-style names must not trip the keyword check."""
    result = rows(call(query_db, sql="SELECT ordered_at FROM orders LIMIT 1"))
    assert result[0]["ordered_at"]


def test_row_cap_is_enforced():
    payload = json.loads(call(query_db, sql=
        "SELECT oi.id FROM order_items oi, orders o, products p"  # cartesian join
    ))
    assert payload["row_count"] == 200
    assert "truncated" in payload


def test_sql_error_is_reported_not_raised():
    payload = json.loads(call(query_db, sql="SELECT * FROM no_such_table"))
    assert "SQL error" in payload["error"]


# --- introspect_schema -----------------------------------------------------

def test_schema_lists_every_table():
    schema = call(introspect_schema)
    for table in ("customers", "orders", "order_items", "products", "reps"):
        assert f"CREATE TABLE {table}" in schema


# --- add_customer: the write path ------------------------------------------

@pytest.mark.parametrize("email", ["", "not-an-email", "missing@domain"])
def test_invalid_email_is_rejected(email):
    payload = json.loads(call(add_customer, name="Test User", email=email))
    assert "error" in payload


def test_blank_name_is_rejected():
    payload = json.loads(call(add_customer, name="   ", email="a@b.co"))
    assert "error" in payload


def test_duplicate_email_is_rejected():
    payload = json.loads(call(add_customer, name="Impostor",
                              email="dana@northwind.example"))
    assert "already exists" in payload["error"]


def test_insert_assigns_the_logged_in_rep(database):
    import sqlite3

    email = "pytest.fixture@example.test"
    conn = sqlite3.connect(database)
    conn.execute("DELETE FROM customers WHERE email = ?", (email,))
    conn.commit()
    conn.close()

    try:
        payload = json.loads(call(add_customer, name="Pytest Fixture",
                                  email=email, company="Testing Inc"))
        assert payload["status"] == "created"

        result = rows(call(query_db,
                           sql=f"SELECT rep_id FROM customers WHERE email = '{email}'"))
        assert result[0]["rep_id"] == 1
    finally:
        conn = sqlite3.connect(database)
        conn.execute("DELETE FROM customers WHERE email = ?", (email,))
        conn.commit()
        conn.close()


# --- chart tools -----------------------------------------------------------

def test_chart_writes_into_outputs():
    result = call(render_pie_chart, title="Test", labels=["a", "b"],
                  values=[1.0, 2.0], filename="pytest_pie.png")
    assert result == "Saved to outputs/pytest_pie.png"
    target = OUTPUTS_DIR / "pytest_pie.png"
    assert target.exists() and target.stat().st_size > 0
    target.unlink()


def test_chart_filename_cannot_escape_outputs():
    result = call(render_bar_chart, title="Escape", labels=["a"], values=[1.0],
                  filename="../../../../evil.png")
    assert result == "Saved to outputs/evil.png"
    escaped = OUTPUTS_DIR.parents[3] / "evil.png"
    assert not escaped.exists()
    (OUTPUTS_DIR / "evil.png").unlink()


@pytest.mark.parametrize("labels,values", [
    (["a", "b"], [1.0]),      # length mismatch
    ([], []),                 # nothing to plot
    (["a"], [-5.0]),          # negative
])
def test_chart_rejects_bad_input(labels, values):
    result = call(render_pie_chart, title="T", labels=labels, values=values,
                  filename="should_not_exist.png")
    assert result.startswith("Error:")
    assert not (OUTPUTS_DIR / "should_not_exist.png").exists()


# --- html ------------------------------------------------------------------

def test_markdown_renders_and_sanitizes():
    html = call(markdown_to_html,
                markdown_text="# Title\n\nHello <script>alert(1)</script>",
                title="Report")
    assert "<h1>Title</h1>" in html
    assert "<script>" not in html
    assert "alert(1)" not in html


def test_template_itself_is_preserved():
    html = call(markdown_to_html, markdown_text="text", title="My Report")
    assert html.startswith("<!doctype html>")
    assert "<title>My Report</title>" in html
    assert "<style>" in html
