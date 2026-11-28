"""Level 5: tools (starter version).

The agent can look up an order, check shipping and issue a refund. It has no
way to do math over the sales table or ask the warehouse about stock, so ask
it for revenue and it either makes up a number or says it can't answer.

Level 4 (guardrails) already protects shipping_status and issue_refund below.

YOUR TASK (level 5)
  1. sales_report()     pandas over the sales table: units and revenue by sku, category or month
  2. check_inventory()  call fake_apis.inventory_lookup
  3. Add them to TOOLS and tell the model when to use them in INSTRUCTION
Stuck? Compare with checkpoints/L5_tools/trailhead_agent/tools.py
"""

from __future__ import annotations

from google.adk.tools import ToolContext

from trailhead_core import fake_apis, store

from . import guardrails

INSTRUCTION = """Tools:
Use get_order for order details and shipping_status for where a package is.
Use issue_refund only when the customer asks for a refund on their own order."""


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
    tool_context.state["last_order_id"] = row["order_id"]  # session state: "that order" now resolves
    return {"status": "ok", "order": dict(row)}


# TODO(level 5): sales_report and check_inventory


def shipping_status(order_id: str) -> dict:
    """Ask the shipping carrier where an order's package is.

    Args:
        order_id: The four digit order number.
    """
    con = store.store()
    row = con.execute("SELECT tracking_number, status FROM orders WHERE order_id = ?", (order_id.strip(),)).fetchone()
    con.close()
    if row is None:
        return {"status": "error", "error": f"order {order_id} not found"}
    if not row["tracking_number"]:
        return {"status": "ok", "order_status": row["status"], "detail": "not shipped yet, no tracking number"}
    try:
        result, attempts = guardrails.call_with_retries(fake_apis.carrier_tracking, row["tracking_number"])
        return {"status": "ok", "attempts": attempts, **result}
    except fake_apis.TransientAPIError as e:
        return {"status": "error", "error": f"carrier unavailable after retries: {e}"}
    except fake_apis.PermanentAPIError as e:
        return {"status": "error", "error": str(e)}


def issue_refund(order_id: str, amount: float, reason: str, tool_context: ToolContext) -> dict:
    """Refund money to the customer through the payment processor. Money moves immediately.

    Args:
        order_id: The four digit order number.
        amount: Dollars to refund.
        reason: Why the customer is getting the refund.
    """
    key = f"{tool_context.invocation_id}:{order_id}:{amount}"  # same call twice in one turn refunds once
    return {"status": "ok", **fake_apis.payments_refund(order_id, amount, reason, idempotency_key=key)}


TOOLS = [set_current_customer, get_order, shipping_status, issue_refund]
