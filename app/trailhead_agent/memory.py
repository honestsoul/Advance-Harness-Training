"""Module 3: memory (starter version).

One shared pile of facts. No owner, no timestamps. recall() returns every
fact that matches, from every customer, oldest first. Maya Chen moved in
November, but her old Boone address comes back first.

YOUR TASK (module 3)
  1. Scope every fact to tool_context.state["customer_id"]
  2. Store a key and a timestamp with each fact
  3. recall() returns only the newest value per key for the current customer
Stuck? Compare with checkpoints/03_memory/trailhead_agent/memory.py
"""

from __future__ import annotations

from datetime import datetime

from google.adk.tools import ToolContext

from trailhead_core import store

INSTRUCTION = """Memory:
Call recall before answering questions about a customer's address or preferences.
Call remember when the customer tells you something about themselves."""


def remember(key: str, value: str, tool_context: ToolContext) -> dict:
    """Save a fact.

    Args:
        key: Short name for the fact, for example "shipping_address".
        value: The fact itself.
    """
    con = store.memory_db()
    # TODO(module 3): no customer_id and the timestamp is never used
    con.execute("INSERT INTO memories VALUES (?, ?, ?, ?)", ("", key, value, datetime.now().isoformat(timespec="seconds")))
    con.commit()
    con.close()
    return {"status": "ok"}


def recall(tool_context: ToolContext, key: str = "") -> dict:
    """Look up remembered facts.

    Args:
        key: Optional fact name such as "shipping_address".
    """
    con = store.memory_db()
    # TODO(module 3): every customer's facts, in insertion order, no way to tell old from new
    rows = con.execute("SELECT key, value FROM memories WHERE ? = '' OR key LIKE ?", (key, f"%{key}%")).fetchall()
    con.close()
    return {"status": "ok", "facts": [f"{r['key']}: {r['value']}" for r in rows]}


TOOLS = [remember, recall]
