"""Run LOYALGUARD on the committed Telco slice and write results.json."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loyalguard import LoyalguardModel, load_csv_rows

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "telco_slice.csv")
OUT = os.path.join(BASE, "results.json")

rows = load_csv_rows(DATA)
model = LoyalguardModel.from_csv(DATA)
sample_row = rows[0]
sample = model.predict({
    "client": sample_row["customerID"],
    "Contract": sample_row["Contract"],
    "InternetService": sample_row["InternetService"],
    "TechSupport": sample_row["TechSupport"],
    "OnlineSecurity": sample_row["OnlineSecurity"],
    "PaperlessBilling": sample_row["PaperlessBilling"],
    "tenure": sample_row["tenure"],
    "MonthlyCharges": sample_row["MonthlyCharges"],
})
clients = []
for r in rows:
    clients.append({
        "client": r["customerID"],
        "Contract": r["Contract"],
        "InternetService": r["InternetService"],
        "TechSupport": r["TechSupport"],
        "OnlineSecurity": r["OnlineSecurity"],
        "PaperlessBilling": r["PaperlessBilling"],
        "tenure": r["tenure"],
        "MonthlyCharges": r["MonthlyCharges"],
    })
ranked = model.rank_book(clients)
high = sum(1 for r in ranked if r["band"] == "HIGH")
medium = sum(1 for r in ranked if r["band"] == "MEDIUM")
low = sum(1 for r in ranked if r["band"] == "LOW")
acc = model.accuracy_on(rows)
result = {
    "model": "LOYALGUARD",
    "currency": "BHD",
    "rows_used": model.n_rows,
    "base_churn_rate_pct": round(model.churn_rate * 100, 2),
    "sample_client": sample["client"],
    "sample_risk_score": sample["risk_score"],
    "sample_band": sample["band"],
    "sample_action": sample["action"],
    "client_count": len(ranked),
    "high_risk_count": high,
    "medium_risk_count": medium,
    "low_risk_count": low,
    "high_risk_share_pct": round(100.0 * high / len(ranked), 2),
    "holdout_accuracy": acc,
    "deploy_health": model.deploy_health(),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
print(json.dumps(result, indent=2))
