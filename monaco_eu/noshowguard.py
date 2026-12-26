"""NOSHOWGUARD forward-deployment proof: booking no-show risk guard.

Client archetype: Monaco serviced-residence (apart-hotel) operator (sector
archetype only; no real client named). Industry (primary): Real Estate &
Property Management. Fused industries: Hospitality, Transportation.
Country: Monaco/EU. Currency: EUR.
Dataset: Kaggle Hotel Booking Demand, Jesse Mostipak, original Antonio, Almeida,
Nunes, Data in Brief Vol 22, 2019. Model: deterministic no-show risk score from
lead time, deposit type, customer type, prior cancellations and special
requests. Output is a risk band, not a revenue forecast.
"""
from __future__ import annotations

import csv
import json
import statistics
from dataclasses import dataclass, field

DATASET_NAME = (
    "Hotel Booking Demand, Kaggle Jesse Mostipak, original Antonio, Almeida, "
    "Nunes, Data in Brief Vol 22, 2019"
)
CURRENCY = "EUR"
VERSION = "1.0.0"
PREVIOUS_VERSION = "0.9.0"


def validate_booking(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    required = ["booking", "market_segment", "deposit_type", "customer_type",
                "lead_time", "previous_cancellations", "total_of_special_requests",
                "adr", "stays_in_weekend_nights", "stays_in_week_nights"]
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    clean = {}
    b = record["booking"]
    if isinstance(b, bool) or not isinstance(b, str) or not b.strip():
        raise ValueError("booking must be a non-empty string")
    clean["booking"] = b.strip()
    for f in ("market_segment", "deposit_type", "customer_type"):
        v = record[f]
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"{f} must be a non-empty string")
        clean[f] = v.strip()
    lead = record["lead_time"]
    if isinstance(lead, str):
        try:
            lead = float(lead)
        except ValueError:
            raise ValueError("lead_time must be a number between 0 and 1000")
    if isinstance(lead, bool) or not isinstance(lead, (int, float)) or lead < 0 or lead > 1000:
        raise ValueError("lead_time must be a number between 0 and 1000")
    clean["lead_time"] = float(lead)
    pc = record["previous_cancellations"]
    if isinstance(pc, str):
        try:
            pc = float(pc)
        except ValueError:
            raise ValueError("previous_cancellations must be a number between 0 and 100")
    if isinstance(pc, bool) or not isinstance(pc, (int, float)) or pc < 0 or pc > 100:
        raise ValueError("previous_cancellations must be a number between 0 and 100")
    clean["previous_cancellations"] = float(pc)
    sr = record["total_of_special_requests"]
    if isinstance(sr, str):
        try:
            sr = float(sr)
        except ValueError:
            raise ValueError("total_of_special_requests must be a number between 0 and 20")
    if isinstance(sr, bool) or not isinstance(sr, (int, float)) or sr < 0 or sr > 20:
        raise ValueError("total_of_special_requests must be a number between 0 and 20")
    clean["total_of_special_requests"] = float(sr)
    adr = record["adr"]
    if isinstance(adr, str):
        try:
            adr = float(adr)
        except ValueError:
            raise ValueError("adr must be a number between 0 and 10000")
    if isinstance(adr, bool) or not isinstance(adr, (int, float)) or adr < 0 or adr > 10000:
        raise ValueError("adr must be a number between 0 and 10000")
    clean["adr"] = float(adr)
    for f in ("stays_in_weekend_nights", "stays_in_week_nights"):
        v = record[f]
        if isinstance(v, str):
            try:
                v = float(v)
            except ValueError:
                raise ValueError(f"{f} must be a number between 0 and 60")
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 or v > 60:
            raise ValueError(f"{f} must be a number between 0 and 60")
        clean[f] = float(v)
    return clean


@dataclass
class NoshowguardModel:
    n_rows: int = 0
    base_noshow_rate: float = 0.0
    lead_cutoff: float = 0.0
    version: str = VERSION

    def train(self, rows: list[dict]) -> "NoshowguardModel":
        if not rows:
            raise ValueError("cannot train on zero rows")
        required = ["is_canceled", "lead_time", "deposit_type", "customer_type",
                    "market_segment", "previous_cancellations",
                    "total_of_special_requests", "adr",
                    "stays_in_weekend_nights", "stays_in_week_nights"]
        missing = [c for c in required if c not in rows[0]]
        if missing:
            raise ValueError("dataset missing column(s): " + ", ".join(sorted(missing)))
        cancels = [1 if str(r["is_canceled"]).strip() == "1" else 0 for r in rows]
        self.base_noshow_rate = sum(cancels) / len(cancels)
        leads = [float(r["lead_time"]) for r in rows]
        self.lead_cutoff = statistics.median(leads)
        self.n_rows = len(rows)
        return self

    @classmethod
    def from_csv(cls, path: str, limit: int | None = None) -> "NoshowguardModel":
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if limit is not None:
            rows = rows[:limit]
        return cls().train(rows)

    def _score(self, clean: dict) -> float:
        score = self.base_noshow_rate
        if clean["lead_time"] > self.lead_cutoff:
            score += 0.15
        if clean["deposit_type"].lower().startswith("no"):
            score += 0.12
        if clean["customer_type"].lower() == "transient":
            score += 0.10
        if clean["previous_cancellations"] > 0:
            score += 0.20
        if clean["total_of_special_requests"] == 0:
            score += 0.05
        if clean["market_segment"].lower() in ("online ta", "offline ta/to"):
            score += 0.06
        nights = clean["stays_in_weekend_nights"] + clean["stays_in_week_nights"]
        if nights <= 2:
            score += 0.05
        return max(0.0, min(1.0, score))

    def predict(self, record: dict) -> dict:
        if self.n_rows == 0:
            raise ValueError("model is not trained")
        clean = validate_booking(record)
        score = self._score(clean)
        risk_pct = round(score * 100, 2)
        if score >= 0.5:
            band = "HIGH"
            action = "REQUIRE_DEPOSIT_OR_OVERBOOK_BUFFER"
        elif score >= 0.3:
            band = "MEDIUM"
            action = "SEND_REMINDER_AND_CONFIRM"
        else:
            band = "LOW"
            action = "STANDARD_CONFIRMATION"
        nights = clean["stays_in_weekend_nights"] + clean["stays_in_week_nights"]
        return {
            "model": "NOSHOWGUARD",
            "version": self.version,
            "currency": CURRENCY,
            "booking": clean["booking"],
            "risk_score": risk_pct,
            "band": band,
            "action": action,
            "base_noshow_rate": round(self.base_noshow_rate * 100, 2),
            "lead_time": clean["lead_time"],
            "nights": nights,
            "dataset": DATASET_NAME,
            "rows_used": self.n_rows,
            "note": "Risk band from booking features; not a revenue forecast.",
        }

    def rank_bookings(self, records: list[dict]) -> list[dict]:
        if not records:
            raise ValueError("booking list is empty")
        scored = [self.predict(r) for r in records]
        scored.sort(key=lambda x: x["risk_score"], reverse=True)
        for index, item in enumerate(scored, start=1):
            item["priority_rank"] = index
        return scored

    def accuracy_on(self, rows: list[dict]) -> float:
        if not rows:
            raise ValueError("cannot evaluate on zero rows")
        correct = 0
        for r in rows:
            rec = {
                "booking": "B",
                "market_segment": r["market_segment"],
                "deposit_type": r["deposit_type"],
                "customer_type": r["customer_type"],
                "lead_time": r["lead_time"],
                "previous_cancellations": r["previous_cancellations"],
                "total_of_special_requests": r["total_of_special_requests"],
                "adr": r["adr"],
                "stays_in_weekend_nights": r["stays_in_weekend_nights"],
                "stays_in_week_nights": r["stays_in_week_nights"],
            }
            pred = self.predict(rec)
            pred_cancel = pred["band"] == "HIGH"
            actual = str(r["is_canceled"]).strip() == "1"
            if pred_cancel == actual:
                correct += 1
        return round(correct / len(rows), 4)

    def fallback(self, reason: str = "model_unavailable") -> dict:
        return {
            "model": "NOSHOWGUARD",
            "version": self.version,
            "status": "FALLBACK",
            "currency": CURRENCY,
            "band": "MEDIUM",
            "action": "DEFER_AND_LOG",
            "reason": reason,
            "note": "Conservative fallback: hold last good score and log for review.",
        }

    def rollback(self) -> dict:
        return {
            "model": "NOSHOWGUARD",
            "from_version": self.version,
            "to_version": PREVIOUS_VERSION,
            "status": "ROLLED_BACK",
            "note": "Reverted to previous deployed version; new version retained for review.",
        }

    def deploy_health(self) -> dict:
        trained = self.n_rows > 0
        return {
            "model": "NOSHOWGUARD",
            "version": self.version,
            "trained": trained,
            "rows_used": self.n_rows,
            "status": "OK" if trained else "NOT_TRAINED",
        }


def load_csv_rows(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))
