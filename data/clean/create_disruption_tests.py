
import pandas as pd
from pathlib import Path

# File locations
CLEAN = Path("data/clean")
TESTING = Path("data/testing")
TESTING.mkdir(parents=True, exist_ok=True)

# Load the product master
products = pd.read_csv(CLEAN / "product_master.csv")

if len(products) < 20:
    raise ValueError("Product Master must contain at least 20 products.")

test_cases = []

# --------------------------------
# 1. STOCK-OUT RISK: 8 cases
# --------------------------------
for n in range(8):
    p = products.iloc[n]

    daily_demand = 5 + n
    current_stock = daily_demand * 3

    test_cases.append({
        "scenario_id": f"TEST{n+1:03d}",
        "product_id": p["product_id"],
        "disruption_type": "STOCKOUT_RISK",
        "actual_disruption": 1,
        "injected": True,
        "current_stock": current_stock,
        "daily_demand_units": daily_demand,
        "stock_cover_days": 3,
        "reorder_point": p["reorder_point"],
        "supplier_name": p["supplier_name"],
        "reliability_score": p["reliability_score"],
        "expected_date": "",
        "actual_date": "",
        "delay_days": 0,
        "root_cause": "Simulated demand exceeds available stock within 7 days"
    })

# --------------------------------
# 2. RISKY SUPPLIER: 6 cases
# --------------------------------
for n in range(6):
    p = products.iloc[8 + n]

    test_cases.append({
        "scenario_id": f"TEST{n+9:03d}",
        "product_id": p["product_id"],
        "disruption_type": "RISKY_SUPPLIER",
        "actual_disruption": 1,
        "injected": True,
        "current_stock": p["stock_units"],
        "daily_demand_units": "",
        "stock_cover_days": "",
        "reorder_point": p["reorder_point"],
        "supplier_name": p["supplier_name"],
        "reliability_score": 0.45,
        "expected_date": "",
        "actual_date": "",
        "delay_days": 0,
        "root_cause": "Supplier reliability deliberately reduced to 0.45 for testing"
    })

# --------------------------------
# 3. LATE SHIPMENT: 6 cases
# --------------------------------
for n in range(6):
    p = products.iloc[14 + n]

    test_cases.append({
        "scenario_id": f"TEST{n+15:03d}",
        "product_id": p["product_id"],
        "disruption_type": "LATE_SHIPMENT",
        "actual_disruption": 1,
        "injected": True,
        "current_stock": p["stock_units"],
        "daily_demand_units": "",
        "stock_cover_days": "",
        "reorder_point": p["reorder_point"],
        "supplier_name": p["supplier_name"],
        "reliability_score": p["reliability_score"],
        "expected_date": "2026-12-01",
        "actual_date": "2026-12-06",
        "delay_days": 5,
        "root_cause": "Shipment deliberately delayed by 5 days for testing"
    })

# Create DataFrame
df = pd.DataFrame(test_cases)

# Verify and save
assert len(df) == 20
assert df["scenario_id"].is_unique

output = TESTING / "disruption_ground_truth.csv"
df.to_csv(output, index=False)

print("20 disruption test cases created successfully!")
print("\nDisruption counts:")
print(df["disruption_type"].value_counts())
print("\nTotal test cases:", len(df))
print("Saved to:", output)
