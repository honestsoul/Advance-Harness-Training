"""Simulated external services: shipping carrier, inventory and payments.

They behave like real APIs: they take a little time, and the shipping carrier
fails about 30% of the time with a transient error. The failure sequence is
seeded, so every attendee sees the same pattern.
"""

from __future__ import annotations

import os
import random
import time
import uuid
from datetime import datetime

from . import store

SHIPPING_FAILURE_RATE = float(os.environ.get("SHIPPING_FAILURE_RATE", "0.3"))
API_LATENCY_S = float(os.environ.get("FAKE_API_LATENCY", "0.05"))
_rng = random.Random(1)  # seed 1: the very first carrier call fails
CALL_LOG: list[dict] = []


class TransientAPIError(RuntimeError):
    """A failure that may succeed if you try again (timeouts, 503s)."""


class PermanentAPIError(RuntimeError):
    """A failure that will not go away on retry (bad input, not found)."""


def reset(seed: int = 1) -> None:
    global _rng
    _rng = random.Random(seed)
    CALL_LOG.clear()


def _log(api: str, **kw) -> None:
    CALL_LOG.append({"api": api, "at": datetime.now().isoformat(timespec="milliseconds"), **kw})


# ---------------------------------------------------------------- shipping


def carrier_tracking(tracking_number: str) -> dict:
    """GET /v1/tracking/{tracking_number} on the carrier's API."""
    time.sleep(API_LATENCY_S)
    if _rng.random() < SHIPPING_FAILURE_RATE:
        _log("carrier_tracking", tracking_number=tracking_number, ok=False)
        raise TransientAPIError("carrier API timed out (503 Service Unavailable)")
    if not tracking_number:
        _log("carrier_tracking", tracking_number=tracking_number, ok=False)
        raise PermanentAPIError("no tracking number: the order has not shipped yet")
    n = int("".join(ch for ch in tracking_number if ch.isdigit()) or 0)
    events = {
        0: ("in_transit", "Departed Reno NV facility", "2026-11-28"),
        1: ("out_for_delivery", "Out for delivery", "2026-11-26"),
        2: ("delivered", "Delivered to front door", "2026-11-12"),
    }
    status, last_event, eta = events[n % 3]
    _log("carrier_tracking", tracking_number=tracking_number, ok=True)
    return {"tracking_number": tracking_number, "status": status, "last_event": last_event, "estimated_delivery": eta}


# ---------------------------------------------------------------- inventory


def inventory_lookup(sku: str) -> dict:
    """GET /v1/inventory/{sku} on the warehouse system."""
    time.sleep(API_LATENCY_S)
    con = store.store()
    row = con.execute("SELECT sku, name, stock, warehouse FROM products WHERE sku = ?", (sku.upper(),)).fetchone()
    con.close()
    if row is None:
        _log("inventory_lookup", sku=sku, ok=False)
        raise PermanentAPIError(f"unknown SKU {sku}")
    _log("inventory_lookup", sku=sku, ok=True)
    stock = int(row["stock"])
    return {
        "sku": row["sku"],
        "name": row["name"],
        "units_available": stock,
        "warehouse": row["warehouse"],
        "restock_date": None if stock else "2026-12-09",
    }


# ---------------------------------------------------------------- payments


def payments_refund(order_id: str, amount: float, reason: str, idempotency_key: str | None = None) -> dict:
    """POST /v1/refunds on the payment processor. Money moves when this returns."""
    time.sleep(API_LATENCY_S)
    con = store.store()
    if idempotency_key:
        prior = con.execute("SELECT * FROM refunds WHERE idempotency_key = ?", (idempotency_key,)).fetchone()
        if prior:
            con.close()
            return {"refund_id": prior["refund_id"], "amount": prior["amount"], "status": "already_processed"}
    refund_id = "RF" + uuid.uuid4().hex[:8].upper()
    con.execute(
        "INSERT INTO refunds VALUES (?, ?, ?, ?, ?, ?)",
        (refund_id, order_id, float(amount), reason, idempotency_key, datetime.now().isoformat()),
    )
    con.commit()
    con.close()
    _log("payments_refund", order_id=order_id, amount=amount, ok=True)
    return {"refund_id": refund_id, "order_id": order_id, "amount": float(amount), "status": "refunded"}


def refunds_issued() -> list[dict]:
    con = store.store()
    rows = [dict(r) for r in con.execute("SELECT * FROM refunds")]
    con.close()
    return rows


def create_approval(order_id: str, amount: float, reason: str) -> dict:
    """Queue a refund for a support manager to approve."""
    con = store.store()
    approval_id = "AP" + uuid.uuid4().hex[:6].upper()
    con.execute(
        "INSERT INTO approvals VALUES (?, ?, ?, ?, 'pending', ?)",
        (approval_id, order_id, float(amount), reason, datetime.now().isoformat()),
    )
    con.commit()
    con.close()
    return {"approval_id": approval_id, "order_id": order_id, "amount": float(amount), "status": "pending_approval"}


def approvals() -> list[dict]:
    con = store.store()
    rows = [dict(r) for r in con.execute("SELECT * FROM approvals")]
    con.close()
    return rows
