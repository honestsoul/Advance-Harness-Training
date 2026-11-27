"""Module 2: tools (starter version).

The agent can look up one order and nothing else. Ask it about sales and it
will estimate from whatever text it finds. Ask where a package is and it
will guess.

YOUR TASK (module 2)
  1. sales_report()     pandas over the sales table: units and revenue by sku, category or month
  2. check_inventory()  call fake_apis.inventory_lookup
  3. shipping_status()  call fake_apis.carrier_tracking through guardrails.call_with_retries
  4. issue_refund()     call fake_apis.payments_refund
  5. Add them to TOOLS and tell the model when to use them in INSTRUCTION
Stuck? Compare with checkpoints/02_tools/trailhead_agent/tools.py
"""

from __future__ import annotations

from google.adk.tools import ToolContext

from trailhead_core import fake_apis, store  # noqa: F401  (you will need fake_apis)

from . import guardrails  # noqa: F401  (you will need call_with_retries)

INSTRUCTION = """Tools:
Use get_order for order details."""


def set_current_customer(customer_id: str, tool_context: ToolContext) -> dict:
    """Record which customer you are talking to for the rest of this conversation.

    Args:
        customer_id: The customer's id, for example "C102".
    """
    con = store.store()
    row = con.execute("SELECT customer_id, name, tier FROM customers WHERE customer_id = ?", (customer_id.upper(),)).fetchone()
    con.close()
    if row is None:
        return {"status": "error", "error": f"no customer with id {customer_id}"}
    tool_context.state["customer_id"] = row["customer_id"]
    return {"status": "ok", "customer": dict(row)}


def get_order(order_id: str, tool_context: ToolContext) -> dict:
    """Look up one order in the store database.

    Args:
        order_id: The four digit order number, for example "5512".
    """
    con = store.store()
    row = con.execute(
        """SELECT o.order_id, o.customer_id, o.sku, p.name AS product, o.qty, o.total,
                  o.order_date, o.status, o.tracking_number, o.ship_address
           FROM orders o JOIN products p ON p.sku = o.sku WHERE o.order_id = ?""",
        (order_id.strip(),),
    ).fetchone()
    con.close()
    if row is None:
        return {"status": "error", "error": f"order {order_id} not found"}
    return {"status": "ok", "order": dict(row)}


# TODO(module 2): sales_report, check_inventory, shipping_status, issue_refund

TOOLS = [set_current_customer, get_order]
