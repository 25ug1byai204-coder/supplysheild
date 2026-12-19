
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
DASHBOARD = BASE / "dashboard"
RULE_FILE = DATA / "alert_rules.json"

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return send_from_directory(DASHBOARD, "index.html")

@app.route("/<path:filename>")
def dashboard_files(filename):
    return send_from_directory(DASHBOARD, filename)

@app.route("/api/rules", methods=["GET"])
def get_rules():
    with open(RULE_FILE, "r") as file:
        rules = json.load(file)

    return jsonify(rules)

@app.route("/api/rules", methods=["POST"])
def save_rules():
    rules = request.get_json(silent=True)

    if not isinstance(rules, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    try:
        stock = float(rules["stockout_threshold_days"])
        supplier = float(rules["supplier_reliability_threshold"])
        delay = float(rules["shipment_delay_threshold_days"])
        severity = str(rules["alert_severity"]).upper()
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Invalid or missing settings"}), 400

    import math

    if (
        not all(math.isfinite(x) for x in [stock, supplier, delay])
        or stock < 0
        or not 0 <= supplier <= 1
        or delay < 0
        or severity not in ["HIGH", "MEDIUM", "LOW"]
    ):
        return jsonify({"error": "Threshold values are out of range"}), 400

    updated_rules = {
        "stockout_threshold_days": stock,
        "supplier_reliability_threshold": supplier,
        "shipment_delay_threshold_days": delay,
        "alert_severity": severity
    }

    with open(RULE_FILE, "w") as file:
        json.dump(updated_rules, file, indent=4)

    return jsonify({
        "message": "Manager rules saved successfully!",
        "rules": updated_rules
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
