
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "validated"

print("\n========== SUPPLY CHAIN KPI CALCULATOR ==========")

# Load datasets
sales = pd.read_csv(DATA / "sales.csv")
stock = pd.read_csv(DATA / "integrated_products.csv")

# Convert numeric columns
sales["quantity"] = pd.to_numeric(
    sales["quantity"], errors="coerce"
).fillna(0)

sales["scheduled_days"] = pd.to_numeric(
    sales["scheduled_days"], errors="coerce"
)

sales["actual_days"] = pd.to_numeric(
    sales["actual_days"], errors="coerce"
)

stock["current_stock"] = pd.to_numeric(
    stock["current_stock"], errors="coerce"
).fillna(0)

# --------------------------------
# 1. FILL RATE
# --------------------------------

print("\n========== FILL RATE ==========")

total_ordered = sales["quantity"].sum()

delivered_mask = (
    sales["delivery_status"]
    .astype(str)
    .str.lower()
    .str.contains("deliver|shipping on time", na=False)
)

fulfilled_quantity = sales.loc[
    delivered_mask, "quantity"
].sum()

fill_rate = (
    fulfilled_quantity / total_ordered * 100
    if total_ordered > 0 else 0
)

print("Total ordered quantity:", total_ordered)
print("Fulfilled quantity:", fulfilled_quantity)
print(f"Fill Rate: {fill_rate:.2f}%")

# --------------------------------
# 2. STOCK COVER DAYS
# --------------------------------

print("\n========== STOCK COVER DAYS ==========")

total_stock = stock["current_stock"].sum()

sales["order_date"] = pd.to_datetime(
    sales["order_date"], errors="coerce"
)

valid_sales = sales.dropna(subset=["order_date"])

if not valid_sales.empty:
    date_range = (
        valid_sales["order_date"].max()
        - valid_sales["order_date"].min()
    ).days + 1

    average_daily_demand = (
        valid_sales["quantity"].sum() / date_range
    )
else:
    average_daily_demand = 0

stock_cover_days = (
    total_stock / average_daily_demand
    if average_daily_demand > 0 else 0
)

print("Total stock:", total_stock)
print(f"Average daily demand: {average_daily_demand:.2f}")
print(f"Stock Cover Days: {stock_cover_days:.2f} days")

# --------------------------------
# 3. ON-TIME DELIVERY
# --------------------------------

print("\n========== ON-TIME DELIVERY ==========")

valid = (
    sales["scheduled_days"].notna()
    & sales["actual_days"].notna()
)

on_time = (
    sales.loc[valid, "actual_days"]
    <= sales.loc[valid, "scheduled_days"]
).sum()

total_shipments = valid.sum()

on_time_delivery = (
    on_time / total_shipments * 100
    if total_shipments > 0 else 0
)

print("Total shipments:", total_shipments)
print("On-time shipments:", on_time)
print(f"On-Time Delivery: {on_time_delivery:.2f}%")

# --------------------------------
# SAVE KPI REPORT
# --------------------------------

report = pd.DataFrame([
    {
        "KPI": "Fill Rate",
        "Value": round(fill_rate, 2),
        "Unit": "%"
    },
    {
        "KPI": "Stock Cover Days",
        "Value": round(stock_cover_days, 2),
        "Unit": "days"
    },
    {
        "KPI": "On-Time Delivery",
        "Value": round(on_time_delivery, 2),
        "Unit": "%"
    }
])

report.to_csv(DATA / "kpi_report.csv", index=False)

print("\n========== FINAL KPI REPORT ==========")
print(report.to_string(index=False))

print("\nKPI report saved successfully!")
print("Location:", DATA / "kpi_report.csv")
