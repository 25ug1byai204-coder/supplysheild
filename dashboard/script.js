
const stockThreshold = document.getElementById("stockThreshold");
const supplierThreshold = document.getElementById("supplierThreshold");
const delayThreshold = document.getElementById("delayThreshold");
const severity = document.getElementById("severity");
const saveButton = document.getElementById("saveButton");
const message = document.getElementById("message");

// Load existing rules from Python backend
async function loadRules() {
    try {
        const response = await fetch("/api/rules");

        if (!response.ok) {
            throw new Error("Could not load alert rules");
        }

        const rules = await response.json();

        stockThreshold.value = rules.stockout_threshold_days;
        supplierThreshold.value = rules.supplier_reliability_threshold;
        delayThreshold.value = rules.shipment_delay_threshold_days;
        severity.value = rules.alert_severity;

        message.textContent = "Existing rules loaded successfully.";
    } catch (error) {
        message.textContent = "Error loading rules: " + error.message;
    }
}

// Save updated rules to Python backend
saveButton.addEventListener("click", async () => {

    const rules = {
        stockout_threshold_days: Number(stockThreshold.value),
        supplier_reliability_threshold: Number(supplierThreshold.value),
        shipment_delay_threshold_days: Number(delayThreshold.value),
        alert_severity: severity.value
    };

    if (
        stockThreshold.value.trim() === "" ||
        supplierThreshold.value.trim() === "" ||
        delayThreshold.value.trim() === "" ||
        !Number.isFinite(rules.stockout_threshold_days) ||
        !Number.isFinite(rules.supplier_reliability_threshold) ||
        !Number.isFinite(rules.shipment_delay_threshold_days) ||
        rules.stockout_threshold_days < 0 ||
        rules.shipment_delay_threshold_days < 0 ||
        rules.supplier_reliability_threshold < 0 ||
        rules.supplier_reliability_threshold > 1
    ) {
        message.textContent = "Please enter valid threshold values.";
        return;
    }

    saveButton.disabled = true;
    message.textContent = "Saving rules...";

    try {
        const response = await fetch("/api/rules", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(rules)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Failed to save rules");
        }

        message.textContent = result.message;
    } catch (error) {
        message.textContent = "Error: " + error.message;
    } finally {
        saveButton.disabled = false;
    }
});

// Load rules when dashboard opens
loadRules();
