
import pandas as pd
from pathlib import Path

# --------------------------------
# 1. PROJECT PATHS
# --------------------------------

BASE = Path(__file__).resolve().parent.parent

DATA = BASE / "data" / "clean"
TESTING = BASE / "data" / "testing"
OUTPUT = BASE / "data" / "validated"

OUTPUT.mkdir(parents=True, exist_ok=True)

# --------------------------------
# 2. DATASET FILES
# --------------------------------

files = {
    "sales": DATA / "sales.csv",
    "stock": DATA / "stock.csv",
    "suppliers": DATA / "suppliers.csv",
    "shipments": DATA / "shipments.csv",
    "returns": DATA / "returns.csv",
    "product_master": DATA / "product_master.csv"
}

datasets = {}
issues = []

# --------------------------------
# 3. LOAD AND CHECK DATASETS
# --------------------------------

print("\n========== DATA LOADING ==========")

for name, path in files.items():

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    df = pd.read_csv(path)
    datasets[name] = df

    print(f"\n{name.upper()}: {len(df)} rows loaded")

    # Check missing values
    missing = int(df.isnull().sum().sum())

    print("Missing values:", missing)

    if missing > 0:
        issues.append({
            "dataset": name,
            "issue": "Missing values",
            "count": missing
        })

    # Check duplicate rows
    duplicates = int(df.duplicated().sum())

    print("Duplicate rows:", duplicates)

    if duplicates > 0:
        issues.append({
            "dataset": name,
            "issue": "Duplicate rows",
            "count": duplicates
        })

# --------------------------------
# 4. STOCK VALIDATION
# --------------------------------

print("\n========== STOCK VALIDATION ==========")

stock = datasets["stock"]

for column in ["current_stock", "reorder_level"]:

    if column in stock.columns:

        invalid = int((stock[column] < 0).sum())

        print(f"Negative {column}: {invalid}")

        if invalid > 0:
            issues.append({
                "dataset": "stock",
                "issue": f"Negative {column}",
                "count": invalid
            })

# --------------------------------
# 5. SUPPLIER VALIDATION
# --------------------------------

print("\n========== SUPPLIER VALIDATION ==========")

suppliers = datasets["suppliers"]

if "lead_time_days" in suppliers.columns:

    invalid = int((suppliers["lead_time_days"] < 0).sum())

    print("Negative lead times:", invalid)

    if invalid > 0:
        issues.append({
            "dataset": "suppliers",
            "issue": "Negative lead time",
            "count": invalid
        })

if "reliability_score" in suppliers.columns:

    invalid = int(
        (
            (suppliers["reliability_score"] < 0) |
            (suppliers["reliability_score"] > 1)
        ).sum()
    )

    print("Invalid reliability scores:", invalid)

    if invalid > 0:
        issues.append({
            "dataset": "suppliers",
            "issue": "Invalid reliability score",
            "count": invalid
        })


# --------------------------------
# 6. PRODUCT AND SUPPLIER RELATIONSHIP CHECK
# --------------------------------

print("\n========== PRODUCT RELATIONSHIP CHECK ==========")

stock = datasets["stock"]
suppliers = datasets["suppliers"]
master = datasets["product_master"]

# Check missing product IDs
missing_stock_ids = stock["product_id"].isna().sum()
missing_supplier_ids = suppliers["product_id"].isna().sum()

# Compare product IDs
stock_ids = set(stock["product_id"].dropna().astype(str))
supplier_ids = set(suppliers["product_id"].dropna().astype(str))

matched = stock_ids.intersection(supplier_ids)

unmatched_stock = stock_ids - supplier_ids
unmatched_supplier = supplier_ids - stock_ids

print("Inventory products:", len(stock_ids))
print("Supplier products:", len(supplier_ids))
print("Matching products:", len(matched))
print("Unmatched inventory products:", len(unmatched_stock))
print("Unmatched supplier products:", len(unmatched_supplier))

# Check primary suppliers
primary = suppliers[
    suppliers["is_primary"].astype(str).str.lower() == "true"
]

primary_counts = primary.groupby("product_id").size()

missing_primary = len(stock_ids - set(primary_counts.index.astype(str)))

print("Products without primary supplier:", missing_primary)

# Save relationship report
relationship_report = pd.DataFrame([{
    "inventory_products": len(stock_ids),
    "supplier_products": len(supplier_ids),
    "matching_products": len(matched),
    "unmatched_inventory": len(unmatched_stock),
    "unmatched_suppliers": len(unmatched_supplier),
    "products_without_primary_supplier": missing_primary,
    "missing_stock_ids": int(missing_stock_ids),
    "missing_supplier_ids": int(missing_supplier_ids)
}])

relationship_report.to_csv(
    OUTPUT / "relationship_report.csv",
    index=False
)

# --------------------------------
# 7. INVALID TEST DATA VALIDATION
# --------------------------------

print("\n========== INVALID DATA TEST ==========")

invalid_file = TESTING / "invalid_test_data.csv"

if invalid_file.exists():

    bad = pd.read_csv(invalid_file)

    checks = {
        "Negative stock": bad["current_stock"] < 0,

        "Missing product ID":
            bad["product_id"].isna() |
            (bad["product_id"].astype(str).str.strip() == ""),

        "Negative lead time":
            bad["lead_time_days"] < 0,

        "Invalid reliability score":
            (bad["reliability_score"] < 0) |
            (bad["reliability_score"] > 1),

        "Negative reorder level":
            bad["reorder_level"] < 0
    }

    detected = 0

    for issue_name, condition in checks.items():

        count = int(condition.sum())

        print(f"{issue_name}: {count} detected")

        if count > 0:

            detected += count

            issues.append({
                "dataset": "invalid_test_data",
                "issue": issue_name,
                "count": count
            })

    print("\nTotal invalid records detected:", detected)

else:
    print("Invalid test file not found!")


# --------------------------------
# QUARANTINE INVALID TEST RECORDS
# --------------------------------

QUARANTINE = OUTPUT / "quarantine"
QUARANTINE.mkdir(parents=True, exist_ok=True)

invalid_file = TESTING / "invalid_test_data.csv"

if invalid_file.exists():
    bad = pd.read_csv(invalid_file)

    bad["validation_status"] = "REJECTED"

    bad.to_csv(
        QUARANTINE / "rejected_test_records.csv",
        index=False
    )

    print("\nQuarantined invalid test records:", len(bad))
    print("Saved to:", QUARANTINE)


# --------------------------------
# 9. SAVE DATA QUALITY REPORT
# --------------------------------

report = pd.DataFrame(
    issues,
    columns=["dataset", "issue", "count"]
)

report.to_csv(
    OUTPUT / "data_quality_report.csv",
    index=False
)

print("\n========== FINAL REPORT ==========")

print("Total datasets loaded:", len(datasets))
print("Total product matches:", len(matched))
print("Total issue types found:", len(issues))
print("Quality report saved successfully!")

print("\nDATA VALIDATION COMPLETED!")
print("Output folder:", OUTPUT)
