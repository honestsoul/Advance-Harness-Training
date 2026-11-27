"""Module 2: analytical tools and simulated APIs (finished version).

The model decides what to do. Code does the math, the lookups and the actions.
"""

from __future__ import annotations

import pandas as pd
from google.adk.tools import ToolContext

from trailhead_core import fake_apis, store

from . import guardrails

INSTRUCTION = """Tools:
Use get_order for order details and shipping_status for where a package is.
Use sales_report for any sales, revenue or units question. Never estimate numbers yourself.
Use check_inventory before promising that something is in stock.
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


def sales_report(start_date: str, end_date: str, category: str = "", sku: str = "", group_by: str = "sku") -> dict:
    """Compute units and revenue from the daily sales table with pandas.

    Args:
        start_date: First day to include, YYYY-MM-DD.
        end_date: Last day to include, YYYY-MM-DD.
        category: Optional product category: tents, apparel, cooking, sleep, packs or water.
        sku: Optional product code such as "TH4471".
        group_by: "sku", "category" or "month".

    Returns:
        Total units, total revenue in dollars and a breakdown table.
    """
    con = store.store()
    df = pd.read_sql_query(
        "SELECT s.date, s.sku, p.name, p.category, s.units, s.revenue FROM sales s JOIN products p ON p.sku = s.sku",
        con,
        parse_dates=["date"],
    )
    con.close()
    df["units"] = df["units"].astype(int)
    df["revenue"] = df["revenue"].astype(float)
    mask = (df["date"] >= start_date) & (df["date"] <= end_date)
    if category:
        mask &= df["category"] == category.lower()
    if sku:
        mask &= df["sku"] == sku.upper()
    sel = df[mask]
    if sel.empty:
        return {"status": "ok", "total_units": 0, "total_revenue": 0.0, "breakdown": []}
    key = {"sku": ["sku", "name"], "category": ["category"], "month": [sel["date"].dt.strftime("%Y-%m").rename("month")]}[group_by]
    table = sel.groupby(key)[["units", "revenue"]].sum().sort_values("revenue", ascending=False).reset_index()
    return {
        "status": "ok",
        "period": f"{start_date} to {end_date}",
        "total_units": int(sel["units"].sum()),
        "total_revenue": round(float(sel["revenue"].sum()), 2),
        "breakdown": table.round(2).to_dict(orient="records"),
    }


def check_inventory(sku: str) -> dict:
    """Ask the warehouse system how many units of a product are available.

    Args:
        sku: Product code such as "TH4417".
    """
    try:
        return {"status": "ok", **fake_apis.inventory_lookup(sku)}
    except fake_apis.PermanentAPIError as e:
        return {"status": "error", "error": str(e)}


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


TOOLS = [set_current_customer, get_order, sales_report, check_inventory, shipping_status, issue_refund]
