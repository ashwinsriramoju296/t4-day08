"""ROTAGUARD forward-deployment proof: rotating equipment condition guard.

Client archetype: Kuwait petrochemical plant operator (sector archetype only; no
real client named). Industry (primary): Observability / Security (locked list
position 46). Fused industries: Hardware / IoT / VLSI / Chip Design,
Manufacturing.
Country: Kuwait. Currency: KWD.
Dataset: NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set,
NASA Ames PCoE, Saxena and Goebel 2008 (used as a proxy for rotating
equipment sensor deviation).
Model: deterministic sensor-deviation condition band from a reference
median/MAD. Output is a condition band, not a remaining-useful-life claim.
"""
from __future__ import annotations

import csv
import json
import statistics
from dataclasses import dataclass, field

DATASET_NAME = (
    "NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, "
    "NASA Ames PCoE, Saxena and Goebel 2008"
)
CURRENCY = "KWD"
VERSION = "1.0.0"
PREVIOUS_VERSION = "0.9.0"
SENSORS = ("s2", "s3", "s4", "s7", "s11", "s12", "s14", "s15")
SENSOR_RANGES = {
    "s2": (550.0, 750.0),
    "s3": (1300.0, 1750.0),
    "s4": (1100.0, 1600.0),
    "s7": (400.0, 700.0),
    "s11": (35.0, 60.0),
    "s12": (400.0, 650.0),
    "s14": (7600.0, 8500.0),
    "s15": (7.0, 10.0),
}
WATCH_BAND = 2.5
CRITICAL_BAND = 5.0


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    required = ["asset", "cycle"] + list(SENSORS)
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    asset = record["asset"]
    if isinstance(asset, bool) or not isinstance(asset, int) or asset < 1 or asset > 1000:
        raise ValueError("asset must be an integer between 1 and 1000")
    cycle = record["cycle"]
    if isinstance(cycle, bool) or not isinstance(cycle, int) or cycle < 1 or cycle > 1000:
        raise ValueError("cycle must be an integer between 1 and 1000")
    clean = {"asset": asset, "cycle": cycle}
    for name, (low, high) in SENSOR_RANGES.items():
        value = record[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
            raise ValueError(f"{name} must be a number")
        if value < low or value > high:
            raise ValueError(f"{name} must be between {low} and {high}")
        clean[name] = float(value)
    return clean


@dataclass
class RotoguardModel:
    n_rows: int = 0
    medians: dict = field(default_factory=dict)
    mads: dict = field(default_factory=dict)
    version: str = VERSION

    def train(self, rows: list[dict]) -> "RotoguardModel":
        if not rows:
            raise ValueError("cannot train on zero rows")
        missing = [c for c in ["unit", "cycle"] + list(SENSORS) if c not in rows[0]]
        if missing:
            raise ValueError("dataset missing column(s): " + ", ".join(sorted(missing)))
        values = {s: [float(r[s]) for r in rows] for s in SENSORS}
        self.medians = {s: statistics.median(values[s]) for s in SENSORS}
        self.mads = {
            s: statistics.median([abs(v - self.medians[s]) for v in values[s]]) or 0.1
            for s in SENSORS
        }
        self.n_rows = len(rows)
        return self

    @classmethod
    def from_csv(cls, path: str, limit: int | None = None) -> "RotoguardModel":
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if limit is not None:
            rows = rows[:limit]
        model_rows = [
            {"unit": r["unit"], "cycle": r["cycle"], **{s: r[s] for s in SENSORS}}
            for r in rows
        ]
        return cls().train(model_rows)

    def predict(self, record: dict) -> dict:
        if self.n_rows == 0:
            raise ValueError("model is not trained")
        clean = validate_record(record)
        deviations = []
        for sensor in SENSORS:
            scale = max(self.mads[sensor], 0.1)
            z = abs(clean[sensor] - self.medians[sensor]) / scale
            deviations.append({"sensor": sensor, "value": clean[sensor], "deviation_score": round(z, 3)})
        deviations.sort(key=lambda d: d["deviation_score"], reverse=True)
        health_score = round(sum(d["deviation_score"] for d in deviations[:2]) / 2, 3)
        if health_score >= CRITICAL_BAND:
            band = "CRITICAL"
            action = "SHUT_DOWN_AND_INSPECT"
        elif health_score >= WATCH_BAND:
            band = "WATCH"
            action = "SCHEDULE_MAINTENANCE_WINDOW"
        else:
            band = "HEALTHY"
            action = "CONTINUE_OPERATIONS"
        return {
            "model": "ROTAGUARD",
            "version": self.version,
            "currency": CURRENCY,
            "asset": clean["asset"],
            "cycle": clean["cycle"],
            "health_score": health_score,
            "band": band,
            "action": action,
            "top_deviation_sensors": deviations[:3],
            "dataset": DATASET_NAME,
            "rows_used": self.n_rows,
            "note": "Condition index from sensor deviation only; not a remaining-useful-life claim.",
        }

    def rank_fleet(self, records: list[dict]) -> list[dict]:
        if not records:
            raise ValueError("fleet snapshot is empty")
        scored = [self.predict(r) for r in records]
        scored.sort(key=lambda x: x["health_score"], reverse=True)
        for index, item in enumerate(scored, start=1):
            item["priority_rank"] = index
        return scored

    def fallback(self, reason: str = "model_unavailable") -> dict:
        return {
            "model": "ROTAGUARD",
            "version": self.version,
            "status": "FALLBACK",
            "currency": CURRENCY,
            "band": "WATCH",
            "action": "DEFER_AND_LOG",
            "reason": reason,
            "note": "Conservative fallback: hold the last good reading and log for review.",
        }

    def rollback(self) -> dict:
        return {
            "model": "ROTAGUARD",
            "from_version": self.version,
            "to_version": PREVIOUS_VERSION,
            "status": "ROLLED_BACK",
            "note": "Reverted to previous deployed version; new version retained for review.",
        }

    def deploy_health(self) -> dict:
        trained = self.n_rows > 0
        return {
            "model": "ROTAGUARD",
            "version": self.version,
            "trained": trained,
            "rows_used": self.n_rows,
            "status": "OK" if trained else "NOT_TRAINED",
        }


def load_csv_rows(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))
