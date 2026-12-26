"""Run ROTOGUARD on the committed C-MAPSS slice and write results.json."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rotoguard import RotoguardModel, SENSORS, load_csv_rows

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "cmapss_slice.csv")
OUT = os.path.join(BASE, "results.json")

rows = load_csv_rows(DATA)
model = RotoguardModel.from_csv(DATA)
fleet_records = [
    {"asset": int(r["unit"]), "cycle": int(r["cycle"]),
     **{s: float(r[s]) for s in SENSORS}}
    for r in rows
]
ranked = model.rank_fleet(fleet_records)
sample = ranked[0]
critical = sum(1 for r in ranked if r["band"] == "CRITICAL")
watch = sum(1 for r in ranked if r["band"] == "WATCH")
healthy = sum(1 for r in ranked if r["band"] == "HEALTHY")
result = {
    "model": "ROTAGUARD",
    "currency": "KWD",
    "rows_used": model.n_rows,
    "sample_asset": sample["asset"],
    "sample_cycle": sample["cycle"],
    "sample_health_score": sample["health_score"],
    "sample_band": sample["band"],
    "sample_action": sample["action"],
    "fleet_size": len(ranked),
    "critical_count": critical,
    "watch_count": watch,
    "healthy_count": healthy,
    "critical_share_pct": round(100.0 * critical / len(ranked), 2),
    "watch_or_above_share_pct": round(100.0 * (critical + watch) / len(ranked), 2),
    "deploy_health": model.deploy_health(),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
print(json.dumps(result, indent=2))
print("top_deviation_sensors:", sample["top_deviation_sensors"])
