from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "retail_sales.csv", parse_dates=["order_date"])
df["gross_sales"] = df["quantity"] * df["unit_price"]
df["net_sales"] = df["gross_sales"] * (1 - df["discount_rate"])
df["month"] = df["order_date"].dt.to_period("M").astype(str)

monthly = df.groupby("month", as_index=False)["net_sales"].sum()
category = (df.groupby("category", as_index=False)
              .agg(orders=("order_id", "nunique"), units=("quantity", "sum"),
                   net_sales=("net_sales", "sum"))
              .sort_values("net_sales", ascending=False))

reports = ROOT / "reports"
reports.mkdir(exist_ok=True)
category.to_csv(reports / "category_summary.csv", index=False)

plt.figure(figsize=(9, 4.8))
plt.plot(monthly["month"], monthly["net_sales"], marker="o")
plt.title("Monthly Net Sales (Synthetic Demo Data)")
plt.xlabel("Month"); plt.ylabel("Net sales")
plt.xticks(rotation=30); plt.tight_layout()
plt.savefig(reports / "monthly_sales.png", dpi=160)
print("Rows:", len(df))
print("Net sales:", round(df["net_sales"].sum(), 2))
print("\nCategory summary:\n", category.to_string(index=False))
print("\nSaved reports to", reports)
