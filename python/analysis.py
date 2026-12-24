"""Clean the data, run the SQL queries (SQLite) and draw charts."""
from pathlib import Path
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA, IMAGES, REPORTS = ROOT / "data", ROOT / "images", ROOT / "reports"
IMAGES.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

orders = pd.read_csv(DATA / "orders_raw.csv")
customers = pd.read_csv(DATA / "customers.csv")
products = pd.read_csv(DATA / "products.csv")

# Cleaning
duplicates = int(orders.duplicated().sum())
orders = orders.drop_duplicates()
missing = int(orders["payment_method"].isna().sum())
orders = orders.fillna({"payment_method": "Unknown"})
print(f"Removed {duplicates} duplicates, filled {missing} missing payment methods")

# Join and calculate
df = orders.merge(customers, on="customer_id", validate="m:1").merge(products, on="product_id", validate="m:1")
assert len(df) == len(orders), "Some orders did not match a customer or product"
df["sales"] = (df.quantity * df.unit_price * (1 - df.discount)).round(2)
df["cost"] = (df.quantity * df.unit_cost).round(2)
df["profit"] = (df.sales - df.cost).round(2)
df.to_csv(DATA / "sales_clean.csv", index=False)

# SQL: revenue counts delivered orders only
con = sqlite3.connect(DATA / "ecommerce.db")
df.to_sql("sales", con, if_exists="replace", index=False)
con.execute("DROP VIEW IF EXISTS v_sales")
con.execute("CREATE VIEW v_sales AS SELECT * FROM sales WHERE status = 'Delivered'")
report = [f"Duplicates removed: {duplicates}", f"Missing values filled: {missing}"]
for block in (ROOT / "sql" / "queries.sql").read_text().split("-- name: ")[1:]:
    name, query = block.split("\n", 1)
    result = pd.read_sql(query, con)
    report.append(f"\n== {name} ==\n{result.to_string(index=False)}")
con.close()
text = "\n".join(report)
(REPORTS / "results.txt").write_text(text)
print(text)

# Charts
done = df[df.status == "Delivered"].copy()
done["month"] = done.order_date.str[:7]
sns.set_theme(style="whitegrid")

def save(name, title, ylabel):
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xlabel("")
    plt.tight_layout()
    plt.savefig(IMAGES / name, dpi=120)
    plt.close()

plt.figure(figsize=(10, 4))
done.groupby("month").sales.sum().div(1e5).plot(marker="o")
save("monthly_revenue.png", "Monthly revenue", "INR lakh")

plt.figure(figsize=(8, 4))
sns.barplot(data=done.groupby("category", as_index=False).profit.sum(), x="category", y="profit")
save("category_profit.png", "Profit by category", "INR")

margin = done.groupby("discount")[["profit", "sales"]].sum()
plt.figure(figsize=(8, 4))
(100 * margin.profit / margin.sales).plot(kind="bar", rot=0)
save("discount_margin.png", "Profit margin by discount level", "Margin %")
