"""Play the support manager: list pending refund approvals and approve one.

    uv run python scripts/approve.py           # list pending
    uv run python scripts/approve.py AP1A2B3C  # approve and pay
"""

from __future__ import annotations

import sys

from trailhead_core import fake_apis, store


def main() -> None:
    pending = [a for a in fake_apis.approvals() if a["status"] == "pending"]
    if len(sys.argv) == 1:
        for a in pending:
            print(f"{a['approval_id']}  order {a['order_id']}  ${a['amount']:.2f}  {a['reason']}")
        if not pending:
            print("no pending approvals")
        return
    target = next((a for a in pending if a["approval_id"] == sys.argv[1]), None)
    if target is None:
        sys.exit(f"no pending approval {sys.argv[1]}")
    result = fake_apis.payments_refund(target["order_id"], target["amount"], target["reason"], idempotency_key=target["approval_id"])
    con = store.store()
    con.execute("UPDATE approvals SET status = 'approved' WHERE approval_id = ?", (target["approval_id"],))
    con.commit()
    con.close()
    print(f"approved {target['approval_id']}: {result}")


if __name__ == "__main__":
    main()
