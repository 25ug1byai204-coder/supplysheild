
import pandas as pd
from pathlib import Path

BASE = Path("data")
ORIGINAL = BASE / "original"
CLEAN = BASE / "clean"

CLEAN.mkdir(parents=True, exist_ok=True)

# Read original datasets
sales = pd.read_csv(ORIGINAL / "sales.csv")
stock = pd.read_csv(ORIGINAL / "inventory.csv")
suppliers = pd.read_csv(ORIGINAL / "supplier_costs (1).csv")
returns = pd.read_csv(ORIGINAL / "returns (1).csv")

# 1. SALES
sales_clean = pd.DataFrame({
    "sales_id": sales["Order Item Id"],
    "order_id": sales["Order Id"],
    "product_id": sales["Product Card Id"].astype(str),
    "customer_id": sales["Customer Id"],
    "order_date": pd.to_datetime(
        sales["order date (DateOrders)"], errors="coerce"
    ),
    "quantity": sales["Order Item Quantity"],
    "unit_price": sales["Order Item Product Price"],
    "sales_amount": sales["Sales"],
    "order_status": sales["Order Status"],
    "delivery_status": sales["Delivery Status"],
    "scheduled_days": sales["Days for shipment (scheduled)"],
    "actual_days": sales["Days for shipping (real)"],
    "late_delivery_risk": sales["Late_delivery_risk"],
    "shipping_mode": sales["Shipping Mode"]
})

# 2. STOCK
stock_clean = stock.rename(columns={
    "stock_units": "current_stock",
    "reorder_point": "reorder_level",
    "warehouse_location": "warehouse",
    "supplier_lead_days": "lead_time_days"
})[[
    "product_id", "category", "current_stock",
    "reorder_level", "warehouse",
    "last_restock_date", "lead_time_days"
]]

# 3. SUPPLIERS
suppliers_clean = suppliers.copy()

suppliers_clean["supplier_id"] = (
    "SUP_" +
    suppliers_clean["supplier_name"]
    .astype(str)
    .str.upper()
    .str.replace(r"[^A-Z0-9]", "", regex=True)
)

suppliers_clean = suppliers_clean[[
    "supplier_id", "product_id", "supplier_name",
    "supplier_rank", "lead_time_days",
    "reliability_score", "min_order_qty",
    "is_primary", "unit_cost_usd"
]]

# 4. SHIPMENTS
order_date = pd.to_datetime(
    sales["order date (DateOrders)"], errors="coerce"
)

shipments_clean = pd.DataFrame({
    "shipment_id": "SHIP_" + sales["Order Item Id"].astype(str),
    "order_id": sales["Order Id"],
    "product_id": sales["Product Card Id"].astype(str),
    "expected_date": (
        order_date +
        pd.to_timedelta(
            sales["Days for shipment (scheduled)"], unit="D"
        )
    ),
    "actual_date": (
        order_date +
        pd.to_timedelta(
            sales["Days for shipping (real)"], unit="D"
        )
    ),
    "scheduled_days": sales["Days for shipment (scheduled)"],
    "actual_days": sales["Days for shipping (real)"],
    "delivery_status": sales["Delivery Status"],
    "late_delivery_risk": sales["Late_delivery_risk"]
})

# 5. RETURNS
returns_clean = returns.rename(columns={
    "transaction_id": "transaction_id",
    "reason": "return_reason",
    "refund_amount_usd": "refund_amount"
})[[
    "return_id", "transaction_id", "customer_id",
    "product_id", "return_date", "return_reason",
    "refund_amount", "restocked"
]]

# Save five standardized files
files = {
    "sales.csv": sales_clean,
    "stock.csv": stock_clean,
    "suppliers.csv": suppliers_clean,
    "shipments.csv": shipments_clean,
    "returns.csv": returns_clean
}

for filename, dataframe in files.items():
    dataframe.to_csv(CLEAN / filename, index=False)
    print(f"Created {filename}: {len(dataframe)} rows")

print("\nAll five CSV files created successfully!")
print("Location: data/clean/")
