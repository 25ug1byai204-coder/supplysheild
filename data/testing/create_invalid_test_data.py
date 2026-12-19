
import pandas as pd
from pathlib import Path

folder = Path("data/testing")
folder.mkdir(parents=True, exist_ok=True)

invalid_data = pd.DataFrame([
    {
        "test_id": "BAD001",
        "product_id": "PROD0001",
        "current_stock": -50,
        "reorder_level": 20,
        "lead_time_days": 10,
        "reliability_score": 0.90,
        "error_type": "Negative stock"
    },
    {
        "test_id": "BAD002",
        "product_id": "",
        "current_stock": 100,
        "reorder_level": 20,
        "lead_time_days": 10,
        "reliability_score": 0.90,
        "error_type": "Missing product ID"
    },
    {
        "test_id": "BAD003",
        "product_id": "PROD0003",
        "current_stock": 100,
        "reorder_level": 20,
        "lead_time_days": -5,
        "reliability_score": 0.90,
        "error_type": "Negative lead time"
    },
    {
        "test_id": "BAD004",
        "product_id": "PROD0004",
        "current_stock": 100,
        "reorder_level": 20,
        "lead_time_days": 10,
        "reliability_score": 1.50,
        "error_type": "Invalid reliability score"
    },
    {
        "test_id": "BAD005",
        "product_id": "PROD0005",
        "current_stock": 100,
        "reorder_level": -10,
        "lead_time_days": 10,
        "reliability_score": 0.90,
        "error_type": "Negative reorder level"
    }
])

invalid_data.to_csv(
    folder / "invalid_test_data.csv",
    index=False
)

print("Invalid test data created!")
print("Total invalid records:", len(invalid_data))
print("File: data/testing/invalid_test_data.csv")
