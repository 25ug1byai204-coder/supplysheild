
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
TESTING = BASE / "data" / "testing"

# Create 10 normal scenarios
normal_tests = []

for i in range(1, 11):
    normal_tests.append({
        "scenario_id": f"NORMAL{i:03d}",
        "product_id": f"PROD{20+i:04d}",
        "disruption_type": "NORMAL",
        "actual_disruption": 0,
        "injected": False,
        "current_stock": 100 + i * 5,
        "daily_demand_units": 5,
        "stock_cover_days": 20 + i,
        "reorder_point": 10,
        "supplier_name": f"Supplier_{i}",
        "reliability_score": 0.85,
        "expected_date": "2026-12-20",
        "actual_date": "2026-12-20",
        "delay_days": 0,
        "root_cause": "No disruption. Stock, supplier and shipment are normal."
    })

normal_df = pd.DataFrame(normal_tests)

output_file = TESTING / "normal_test_cases.csv"
normal_df.to_csv(output_file, index=False)

print("10 normal test cases created successfully!")
print("Saved at:", output_file)
print(normal_df.to_string(index=False))
