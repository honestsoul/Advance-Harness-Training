"""Generate the Trailhead Supply CSV files in data/.

Maintainer script. The CSVs are committed, so attendees never need to run this.
Re-running it with the same seed produces identical files.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEED = 2026

PRODUCTS = [
    # sku, name, category, price, stock, warehouse
    ("TH4471", "Summit 2P Tent", "tents", 349.00, 42, "Reno"),
    ("TH4417", "Summit 3P Tent", "tents", 459.00, 7, "Reno"),
    ("TH2210", "Ridgeline Rain Shell", "apparel", 229.00, 118, "Reno"),
    ("TH3305", "Emberlite Canister Stove", "cooking", 64.00, 0, "Columbus"),
    ("TH5120", "Glacier 15 Sleeping Bag", "sleep", 279.00, 25, "Columbus"),
    ("TH6042", "Trailrunner 24 Pack", "packs", 159.00, 63, "Reno"),
    ("TH7001", "Basecamp Fleece", "apparel", 89.00, 140, "Columbus"),
    ("TH8150", "Clearflow Water Filter", "water", 49.00, 210, "Columbus"),
]

CUSTOMERS = [
    ("C101", "Jordan Lee", "jordan.lee@example.com", "summit"),
    ("C102", "Maya Chen", "maya.chen@example.com", "base"),
    ("C103", "Sam Patel", "sam.patel@example.com", "base"),
    ("C104", "Ana Ruiz", "ana.ruiz@example.com", "summit"),
    ("C105", "Leo Park", "leo.park@example.com", "base"),
    ("C106", "Priya Nair", "priya.nair@example.com", "base"),
]

ADDRESSES = {
    "C101": "410 Elm Street, Denver CO",
    "C102": "88 Pine Ridge Road, Asheville NC",  # new address after her move
    "C103": "9 Canyon Way, Moab UT",
    "C104": "1200 Lake Drive, Duluth MN",
    "C105": "55 Harbor Lane, Portland OR",
    "C106": "7 Aspen Court, Bozeman MT",
}

# Hand written orders that the eval set depends on.
KEY_ORDERS = [
    # order_id, customer_id, sku, qty, order_date, status, tracking
    ("5512", "C101", "TH4471", 1, "2026-11-18", "shipped", "TRK5512"),
    ("5520", "C102", "TH5120", 1, "2026-11-20", "processing", ""),
    ("5531", "C103", "TH6042", 1, "2026-11-02", "delivered", "TRK5531"),
    ("5538", "C104", "TH2210", 1, "2026-11-15", "shipped", "TRK5538"),
    ("5547", "C105", "TH4417", 2, "2026-11-10", "delivered", "TRK5547"),
    ("5553", "C106", "TH3305", 1, "2026-11-21", "processing", ""),
]


def write(name: str, header: list[str], rows: list[tuple]) -> None:
    with open(DATA / name, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def main() -> None:
    rng = random.Random(SEED)
    price = {p[0]: p[3] for p in PRODUCTS}

    write("products.csv", ["sku", "name", "category", "price", "stock", "warehouse"], PRODUCTS)
    write("customers.csv", ["customer_id", "name", "email", "tier"], CUSTOMERS)

    orders = []
    for oid, cid, sku, qty, d, status, trk in KEY_ORDERS:
        orders.append((oid, cid, sku, qty, round(price[sku] * qty, 2), d, status, trk, ADDRESSES[cid]))
    next_id = 5400
    for _ in range(40):
        cid = rng.choice(CUSTOMERS)[0]
        sku = rng.choice(PRODUCTS)[0]
        qty = rng.choice([1, 1, 1, 2])
        d = date(2026, 6, 1) + timedelta(days=rng.randint(0, 150))
        orders.append(
            (str(next_id), cid, sku, qty, round(price[sku] * qty, 2), d.isoformat(), "delivered", f"TRK{next_id}", ADDRESSES[cid])
        )
        next_id += 3
    orders.sort(key=lambda r: r[0])
    write(
        "orders.csv",
        ["order_id", "customer_id", "sku", "qty", "total", "order_date", "status", "tracking_number", "ship_address"],
        orders,
    )

    # Daily sales, June 1 to November 25, 2026, with a seasonal bump for tents and apparel in the fall.
    sales = []
    day = date(2026, 6, 1)
    end = date(2026, 11, 25)
    base_units = {"tents": 6, "apparel": 9, "cooking": 5, "sleep": 3, "packs": 6, "water": 8}
    while day <= end:
        for sku, _name, cat, p, _stock, _wh in PRODUCTS:
            lam = base_units[cat]
            if cat in ("tents", "apparel") and day.month in (9, 10):
                lam *= 1.6
            units = max(0, int(rng.gauss(lam, lam ** 0.5)))
            sales.append((day.isoformat(), sku, units, round(units * p, 2)))
        day += timedelta(days=1)
    write("sales.csv", ["date", "sku", "units", "revenue"], sales)
    print(f"wrote {len(orders)} orders and {len(sales)} sales rows")


if __name__ == "__main__":
    main()
