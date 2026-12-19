
import pandas as pd
from pathlib import Path

# Project paths
BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "validated"
OUTPUT = BASE / "data" / "validated"

print("\n========== DATA INTEGRATION ==========")

# Load datasets
stock = pd.read_csv(DATA / "stock.csv")
suppliers = pd.read_csv(DATA / "suppliers.csv")
products = pd.read_csv(DATA / "product_master.csv")

print("Stock records:", len(stock))
print("Supplier records:", len(suppliers))
print("Product master records:", len(products))

# Select primary supplier for each product
primary_suppliers = suppliers[
    suppliers["is_primary"].astype(str).str.lower().isin(["true", "1"])
].copy()

# Keep one primary supplier per product
primary_suppliers = primary_suppliers.drop_duplicates(
    subset=["product_id"]
)

# Merge inventory with product master
integrated = pd.merge(
    stock,
    products,
    on="product_id",
    how="left",
    suffixes=("_stock", "_master")
)

# Merge primary supplier details
integrated = pd.merge(
    integrated,
    primary_suppliers,
    on="product_id",
    how="left",
    suffixes=("", "_supplier")
)

# Check missing supplier matches
missing_suppliers = integrated["supplier_name"].isna().sum()

print("\n========== INTEGRATION REPORT ==========")
print("Total integrated products:", len(integrated))
print("Missing supplier matches:", missing_suppliers)
print("Duplicate product IDs:", integrated["product_id"].duplicated().sum())

# Save integrated dataset
output_file = OUTPUT / "integrated_products.csv"
integrated.to_csv(output_file, index=False)

print("\nIntegrated dataset saved successfully!")
print("File:", output_file)
