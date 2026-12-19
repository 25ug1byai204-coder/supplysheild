
import pandas as pd
from pathlib import Path

original = Path("data/original")
clean = Path("data/clean")

inventory = pd.read_csv(original / "inventory.csv")
suppliers = pd.read_csv(original / "supplier_costs (1).csv")

# Select primary supplier for each product
primary = suppliers[
    suppliers["is_primary"].astype(str).str.lower() == "true"
].copy()

# Merge inventory with its primary supplier
product_master = inventory.merge(
    primary,
    on=["product_id", "category"],
    how="left",
    validate="one_to_one"
)

# Save the combined dataset
product_master.to_csv(
    clean / "product_master.csv",
    index=False
)

print("Product Master created successfully!")
print("Total products:", len(product_master))
print("Missing supplier names:",
      product_master["supplier_name"].isna().sum())
print("Saved to: data/clean/product_master.csv")
