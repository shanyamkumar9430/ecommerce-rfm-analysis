"""Generate a small synthetic e-commerce transaction dataset.

I did not have a real shop's data, so this file makes demo data with a
fixed seed. Anyone can re-run it and get the exact same CSV.
The README says clearly that the data is synthetic.
"""

import random
from datetime import date, timedelta

import pandas as pd

CATEGORIES = ["Electronics", "Fashion", "Home", "Beauty", "Sports", "Books"]
# Electronics orders are usually costlier than books, so amounts differ.
CATEGORY_MULTIPLIER = {
    "Electronics": 1.8, "Fashion": 1.0, "Home": 1.2,
    "Beauty": 0.7, "Sports": 0.9, "Books": 0.45,
}
CITIES = ["Jaipur", "Delhi", "Mumbai", "Bengaluru", "Pune", "Lucknow", "Indore"]

# Each customer type buys differently, so the RFM segments are not all equal.
# (share of customers, min orders, max orders, typical order value in rupees,
#  days since last order range)
CUSTOMER_TYPES = {
    "frequent": (0.15, 12, 24, 2400, (0, 25)),
    "regular": (0.35, 5, 11, 1500, (5, 70)),
    "occasional": (0.30, 2, 5, 950, (30, 160)),
    "one_time": (0.20, 1, 1, 700, (0, 320)),
}

SNAPSHOT_DATE = date(2026, 12, 31)


def generate_transactions(n_customers=500, seed=42):
    rng = random.Random(seed)
    rows = []
    order_id = 10001

    types = list(CUSTOMER_TYPES.keys())
    weights = [CUSTOMER_TYPES[t][0] for t in types]

    for i in range(1, n_customers + 1):
        customer_id = f"CUST{i:04d}"
        city = rng.choice(CITIES)
        ctype = rng.choices(types, weights=weights)[0]
        _, min_orders, max_orders, typical_value, recency_range = CUSTOMER_TYPES[ctype]

        n_orders = rng.randint(min_orders, max_orders)
        last_order = SNAPSHOT_DATE - timedelta(days=rng.randint(*recency_range))

        order_dates = [last_order]
        current = last_order
        for _ in range(n_orders - 1):
            current = current - timedelta(days=rng.randint(7, 45))
            if current < date(2026, 1, 1):
                break
            order_dates.append(current)

        for order_date in sorted(order_dates):
            category = rng.choice(CATEGORIES)
            # Order values vary around the typical value for that type,
            # scaled by the category (electronics cost more than books).
            base = rng.gauss(typical_value, typical_value * 0.45)
            amount = round(max(199, base * CATEGORY_MULTIPLIER[category]), 2)
            rows.append(
                {
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "order_date": order_date.isoformat(),
                    "category": category,
                    "city": city,
                    "amount": amount,
                    # A few cancelled orders, so the cleaning step has real work.
                    "status": "cancelled" if rng.random() < 0.03 else "completed",
                }
            )
            order_id += 1

    df = pd.DataFrame(rows).sort_values("order_date").reset_index(drop=True)
    return df


if __name__ == "__main__":
    data = generate_transactions()
    data.to_csv("data/transactions.csv", index=False)
    print(f"Saved {len(data)} transactions for {data['customer_id'].nunique()} customers")
    print(data.head())
