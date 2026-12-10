from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "automotive_sales.csv"
REPORTS = ROOT / "reports"

def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

    df = pd.read_csv(DATA_FILE, parse_dates=["order_date"])
    required = {"order_date", "order_id", "brand", "product", "category",
                "quantity", "unit_price", "discount_rate", "city", "fuel_type"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))

    df["gross_sales"] = df["quantity"] * df["unit_price"]
    df["discount_value"] = df["gross_sales"] * df["discount_rate"].clip(0, 1)
    df["net_sales"] = df["gross_sales"] - df["discount_value"]
    df["month"] = df["order_date"].dt.to_period("M").astype(str)

    REPORTS.mkdir(exist_ok=True)
    monthly = df.groupby("month", as_index=False)["net_sales"].sum()
    brands = (df.groupby("brand", as_index=False)
              .agg(vehicles_sold=("quantity", "sum"),
                   net_revenue=("net_sales", "sum"),
                   average_price=("unit_price", "mean"))
              .sort_values("net_revenue", ascending=False))
    categories = (df.groupby("category", as_index=False)
                  .agg(vehicles_sold=("quantity", "sum"),
                       net_revenue=("net_sales", "sum"))
                  .sort_values("net_revenue", ascending=False))
    cities = (df.groupby("city", as_index=False)
              .agg(vehicles_sold=("quantity", "sum"),
                   net_revenue=("net_sales", "sum"))
              .sort_values("net_revenue", ascending=False))

    monthly.to_csv(REPORTS / "monthly_revenue.csv", index=False)
    brands.to_csv(REPORTS / "brand_performance.csv", index=False)
    categories.to_csv(REPORTS / "body_type_performance.csv", index=False)
    cities.to_csv(REPORTS / "city_performance.csv", index=False)

    plt.figure(figsize=(11, 5))
    plt.plot(monthly["month"], monthly["net_sales"], marker="o", linewidth=2)
    plt.title("AutoVista | Monthly Net Revenue (Synthetic Demo Data)")
    plt.xlabel("Month")
    plt.ylabel("Net revenue (INR)")
    plt.xticks(rotation=45, ha="right")
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(REPORTS / "monthly_revenue.png", dpi=180)
    plt.close()

    print(f"Rows analysed: {len(df):,}")
    print(f"Unique orders: {df['order_id'].nunique():,}")
    print(f"Net revenue: INR {df['net_sales'].sum():,.0f}")
    print("\nTop brands by revenue:")
    print(brands.head(10).to_string(index=False))
    print(f"\nReports saved to: {REPORTS}")

if __name__ == "__main__":
    main()
