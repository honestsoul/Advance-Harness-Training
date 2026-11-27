"""Module 3: persistent memory with scope and time (finished version).

Two kinds of memory:
  session state   ADK's tool_context.state. Lives for one conversation:
                  the current customer id, the last order looked up.
  long term       memory.db. Survives across conversations. Every fact has an
                  owner (customer_id), a key and a timestamp, and the newest wins.
"""

from __future__ import annotations

from datetime import datetime

from google.adk.tools import ToolContext

from trailhead_core import store

INSTRUCTION = """Memory:
Call recall before answering questions about a customer's address, preferences or past requests.
Call remember when the customer tells you a lasting fact about themselves, such as a new address or how they like to be contacted.
Use short keys like shipping_address or preferred_contact.
Memory only ever covers the current customer."""


def _customer(tool_context: ToolContext) -> str | None:
    return tool_context.state.get("customer_id")


def remember(key: str, value: str, tool_context: ToolContext) -> dict:
    """Save a lasting fact about the current customer.

    Args:
        key: Short snake_case name for the fact, for example "shipping_address".
        value: The fact itself, for example "88 Pine Ridge Road, Asheville NC".
    """
    customer_id = _customer(tool_context)
    if not customer_id:
        return {"status": "error", "error": "no current customer, call set_current_customer first"}
    con = store.memory_db()
    con.execute(
        "INSERT INTO memories VALUES (?, ?, ?, ?)",
        (customer_id, key.strip().lower(), value.strip(), datetime.now().isoformat(timespec="seconds")),
    )
    con.commit()
    con.close()
    return {"status": "ok", "saved": {"customer_id": customer_id, "key": key, "value": value}}


def recall(tool_context: ToolContext, key: str = "") -> dict:
    """Look up what we know about the current customer. Returns only the newest value per key.

    Args:
        key: Optional fact name such as "shipping_address". Leave empty to get every fact.
    """
    customer_id = _customer(tool_context)
    if not customer_id:
        return {"status": "error", "error": "no current customer, call set_current_customer first"}
    con = store.memory_db()
    # SQLite returns the value from the row holding MAX(updated_at): newest fact wins.
    rows = con.execute(
        """SELECT key, value, MAX(updated_at) AS updated_at FROM memories
           WHERE customer_id = ? AND (? = '' OR key = ?)
           GROUP BY key ORDER BY key""",
        (customer_id, key.strip().lower(), key.strip().lower()),
    ).fetchall()
    con.close()
    return {"status": "ok", "customer_id": customer_id, "facts": [dict(r) for r in rows]}


TOOLS = [remember, recall]
