"""Create synthetic e-commerce data (fixed seed, so it is reproducible)."""
from pathlib import Path
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
DATA.mkdir(exist_ok=True)
rng = np.random.default_rng(42)

# Customers
regions = {"Hyderabad": "South", "Bengaluru": "South", "Delhi": "North",
           "Jaipur": "North", "Mumbai": "West", "Pune": "West",
           "Kolkata": "East", "Patna": "East"}
city = rng.choice(list(regions), 2500)
customers = pd.DataFrame({
    "customer_id": np.arange(1, 2501),
    "city": city,
    "region": [regions[c] for c in city],
    "segment": rng.choice(["Consumer", "Corporate", "Home Office"], 2500, p=[.6, .25, .15]),
})

# Products: (lowest price, highest price, cost as a share of price)
cats = {"Electronics": (800, 25000, .82), "Fashion": (300, 3000, .60),
        "Home": (400, 8000, .70), "Beauty": (150, 2000, .55), "Sports": (300, 6000, .68)}
rows = []
for cat, (low, high, share) in cats.items():
    for i in range(1, 21):
        price = int(rng.integers(low, high))
        rows.append((len(rows) + 1, f"{cat} Item {i:02d}", cat, price, round(price * share, 2)))
products = pd.DataFrame(rows, columns=["product_id", "product_name", "category", "unit_price", "unit_cost"])

# Orders (one product per order, to keep the project small)
n = 12000
dates = pd.date_range("2024-01-01", "2025-12-31")
weight = np.where(dates.month.isin([10, 11]), 1.6, 1.0) * np.linspace(1, 1.3, len(dates))
orders = pd.DataFrame({
    "order_id": np.arange(1, n + 1),
    "order_date": np.sort(rng.choice(dates, n, p=weight / weight.sum())),
    "customer_id": rng.integers(1, 2501, n),
    "product_id": rng.integers(1, 101, n),
    "quantity": rng.integers(1, 5, n),
    "discount": rng.choice([0, .05, .10, .20, .30], n, p=[.4, .2, .2, .12, .08]),
    "status": rng.choice(["Delivered", "Returned", "Cancelled"], n, p=[.9, .06, .04]),
    "payment_method": rng.choice(["UPI", "Card", "COD", "Net Banking"], n, p=[.45, .25, .22, .08]),
})

# Add problems to clean: missing values and duplicate rows
orders.loc[rng.choice(n, 200, replace=False), "payment_method"] = np.nan
orders = pd.concat([orders, orders.sample(150, random_state=42)], ignore_index=True)

customers.to_csv(DATA / "customers.csv", index=False)
products.to_csv(DATA / "products.csv", index=False)
orders.to_csv(DATA / "orders_raw.csv", index=False)
print(f"Data created: {len(orders)} raw order rows")
