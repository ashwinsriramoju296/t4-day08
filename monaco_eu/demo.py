"""Run NOSHOWGUARD on the committed Hotel slice and write results.json."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noshowguard import NoshowguardModel, load_csv_rows

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "hotel_slice.csv")
OUT = os.path.join(BASE, "results.json")

rows = load_csv_rows(DATA)
model = NoshowguardModel.from_csv(DATA)
sample_row = rows[0]
sample = model.predict({
    "booking": "B0",
    "market_segment": sample_row["market_segment"],
    "deposit_type": sample_row["deposit_type"],
    "customer_type": sample_row["customer_type"],
    "lead_time": sample_row["lead_time"],
    "previous_cancellations": sample_row["previous_cancellations"],
    "total_of_special_requests": sample_row["total_of_special_requests"],
    "adr": sample_row["adr"],
    "stays_in_weekend_nights": sample_row["stays_in_weekend_nights"],
    "stays_in_week_nights": sample_row["stays_in_week_nights"],
})
bookings = []
for i, r in enumerate(rows):
    bookings.append({
        "booking": "B" + str(i),
        "market_segment": r["market_segment"],
        "deposit_type": r["deposit_type"],
        "customer_type": r["customer_type"],
        "lead_time": r["lead_time"],
        "previous_cancellations": r["previous_cancellations"],
        "total_of_special_requests": r["total_of_special_requests"],
        "adr": r["adr"],
        "stays_in_weekend_nights": r["stays_in_weekend_nights"],
        "stays_in_week_nights": r["stays_in_week_nights"],
    })
ranked = model.rank_bookings(bookings)
high = sum(1 for r in ranked if r["band"] == "HIGH")
medium = sum(1 for r in ranked if r["band"] == "MEDIUM")
low = sum(1 for r in ranked if r["band"] == "LOW")
acc = model.accuracy_on(rows)
result = {
    "model": "NOSHOWGUARD",
    "currency": "EUR",
    "rows_used": model.n_rows,
    "base_noshow_rate_pct": round(model.base_noshow_rate * 100, 2),
    "sample_booking": sample["booking"],
    "sample_risk_score": sample["risk_score"],
    "sample_band": sample["band"],
    "sample_action": sample["action"],
    "booking_count": len(ranked),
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
