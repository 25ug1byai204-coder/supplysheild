
import pandas as pd
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
TESTING = BASE / "data" / "testing"
OUTPUT = BASE / "data" / "validated"
RULE_FILE = BASE / "data" / "alert_rules.json"

OUTPUT.mkdir(parents=True, exist_ok=True)

print("\n======================================")
print(" SUPPLYSHIELD DISRUPTION DETECTOR")
print("======================================")

# 1. Load manager-editable rules
with open(RULE_FILE, "r") as file:
    rules = json.load(file)

stock_limit = float(rules["stockout_threshold_days"])
supplier_limit = float(rules["supplier_reliability_threshold"])
delay_limit = float(rules["shipment_delay_threshold_days"])
severity = str(rules["alert_severity"]).upper()

print("\nMANAGER CONFIGURATION")
print("Stock cover threshold:", stock_limit)
print("Supplier reliability threshold:", supplier_limit)
print("Shipment delay threshold:", delay_limit)
print("Alert severity:", severity)

# 2. Load test datasets
disruptions = pd.read_csv(
    TESTING / "disruption_ground_truth.csv"
)

normal = pd.read_csv(
    TESTING / "normal_test_cases.csv"
)

df = pd.concat([disruptions, normal], ignore_index=True)

print("\nTotal test scenarios:", len(df))

# 3. Convert numeric columns
for col in [
    "stock_cover_days",
    "reliability_score",
    "delay_days",
    "actual_disruption"
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 4. Apply editable detection rules
df["stockout_detected"] = (
    df["stock_cover_days"].notna()
    & (df["stock_cover_days"] <= stock_limit)
)

df["supplier_risk_detected"] = (
    df["reliability_score"].notna()
    & (df["reliability_score"] <= supplier_limit)
)

df["late_shipment_detected"] = (
    df["delay_days"].notna()
    & (df["delay_days"] > delay_limit)
)

# 5. Generate alerts
alerts = []

for _, row in df.iterrows():

    if row["stockout_detected"]:
        alerts.append({
            "scenario_id": row["scenario_id"],
            "product_id": row["product_id"],
            "alert_type": "STOCKOUT_RISK",
            "severity": severity,
            "root_cause": (
                f"Stock cover is {row['stock_cover_days']} days; "
                f"threshold is {stock_limit} days."
            )
        })

    if row["supplier_risk_detected"]:
        alerts.append({
            "scenario_id": row["scenario_id"],
            "product_id": row["product_id"],
            "alert_type": "RISKY_SUPPLIER",
            "severity": severity,
            "root_cause": (
                f"Supplier reliability is "
                f"{row['reliability_score']:.2f}; "
                f"threshold is {supplier_limit}."
            )
        })

    if row["late_shipment_detected"]:
        alerts.append({
            "scenario_id": row["scenario_id"],
            "product_id": row["product_id"],
            "alert_type": "LATE_SHIPMENT",
            "severity": severity,
            "root_cause": (
                f"Shipment delay is {row['delay_days']} days; "
                f"threshold is {delay_limit} days."
            )
        })

alerts_df = pd.DataFrame(
    alerts,
    columns=[
        "scenario_id",
        "product_id",
        "alert_type",
        "severity",
        "root_cause"
    ]
)

alerts_df.to_csv(
    OUTPUT / "disruption_alerts.csv",
    index=False
)

# 6. Evaluate detection
df["predicted_disruption"] = (
    df["stockout_detected"]
    | df["supplier_risk_detected"]
    | df["late_shipment_detected"]
).astype(int)

df["actual_disruption"] = (
    df["actual_disruption"].fillna(0).astype(int)
)

tp = (
    (df["actual_disruption"] == 1)
    & (df["predicted_disruption"] == 1)
).sum()

fp = (
    (df["actual_disruption"] == 0)
    & (df["predicted_disruption"] == 1)
).sum()

fn = (
    (df["actual_disruption"] == 1)
    & (df["predicted_disruption"] == 0)
).sum()

tn = (
    (df["actual_disruption"] == 0)
    & (df["predicted_disruption"] == 0)
).sum()

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
accuracy = (tp + tn) / len(df) if len(df) else 0

print("\n========== ALERT SUMMARY ==========")
print("Total alerts:", len(alerts_df))

if not alerts_df.empty:
    print(alerts_df["alert_type"].value_counts())

print("\n========== EVALUATION ==========")
print("True Positives:", tp)
print("False Positives:", fp)
print("False Negatives:", fn)
print("True Negatives:", tn)
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall: {recall * 100:.2f}%")
print(f"Accuracy: {accuracy * 100:.2f}%")

# 7. Save evaluation report
evaluation = pd.DataFrame([{
    "total_test_cases": len(df),
    "true_positives": tp,
    "false_positives": fp,
    "false_negatives": fn,
    "true_negatives": tn,
    "precision_percent": round(precision * 100, 2),
    "recall_percent": round(recall * 100, 2),
    "accuracy_percent": round(accuracy * 100, 2)
}])

evaluation.to_csv(
    OUTPUT / "disruption_evaluation.csv",
    index=False
)

print("\nReports saved successfully!")
print("data/validated/disruption_alerts.csv")
print("data/validated/disruption_evaluation.csv")

print("\nDISRUPTION DETECTION COMPLETED!")
