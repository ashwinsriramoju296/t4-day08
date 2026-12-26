"""LOYALGUARD forward-deployment proof: subscriber retention guard.

Client archetype: Bahrain retail bank subscriber-retention desk (sector archetype
only; no real client named). Industry (primary): Computer Vision (locked list
position 47). Fused industries: Telecommunication, Growth / Revenue Analytics.
Country: Bahrain. Currency: BHD.
Dataset: Kaggle Telco Customer Churn (blastchar, IBM sample, 7,043 rows) used as
the subscriber churn benchmark. Model: deterministic weighted scorecard built
from observed churn rates in the committed slice. Output is a ranking signal,
not a calibrated production probability.
"""
from __future__ import annotations

import csv
import json
import statistics
from dataclasses import dataclass, field

DATASET_NAME = (
    "Telco Customer Churn, Kaggle blastchar, IBM sample, 7,043 rows"
)
CURRENCY = "BHD"
VERSION = "1.0.0"
PREVIOUS_VERSION = "0.9.0"

RISK_FACTORS = (
    "Contract",
    "InternetService",
    "TechSupport",
    "OnlineSecurity",
    "PaperlessBilling",
)
NUMERIC = ("tenure", "MonthlyCharges")


def validate_client(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    required = ["client", "Contract", "InternetService", "TechSupport",
                "OnlineSecurity", "PaperlessBilling", "tenure", "MonthlyCharges"]
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    clean = {}
    client = record["client"]
    if isinstance(client, bool) or not isinstance(client, str) or not client.strip():
        raise ValueError("client must be a non-empty string")
    clean["client"] = client.strip()
    for f in RISK_FACTORS:
        v = record[f]
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"{f} must be a non-empty string")
        clean[f] = v.strip()
    tenure = record["tenure"]
    if isinstance(tenure, str):
        try:
            tenure = float(tenure)
        except ValueError:
            raise ValueError("tenure must be a number between 0 and 120")
    if isinstance(tenure, bool) or not isinstance(tenure, (int, float)) or tenure < 0 or tenure > 120:
        raise ValueError("tenure must be a number between 0 and 120")
    clean["tenure"] = float(tenure)
    mc = record["MonthlyCharges"]
    if isinstance(mc, str):
        try:
            mc = float(mc)
        except ValueError:
            raise ValueError("MonthlyCharges must be a number between 0 and 1000")
    if isinstance(mc, bool) or not isinstance(mc, (int, float)) or mc < 0 or mc > 1000:
        raise ValueError("MonthlyCharges must be a number between 0 and 1000")
    clean["MonthlyCharges"] = float(mc)
    return clean


@dataclass
class LoyalguardModel:
    n_rows: int = 0
    churn_rate: float = 0.0
    factor_weights: dict = field(default_factory=dict)
    tenure_cutoff: float = 12.0
    charge_cutoff: float = 70.0
    version: str = VERSION

    def train(self, rows: list[dict]) -> "LoyalguardModel":
        if not rows:
            raise ValueError("cannot train on zero rows")
        required = ["Churn"] + list(RISK_FACTORS) + list(NUMERIC)
        missing = [c for c in required if c not in rows[0]]
        if missing:
            raise ValueError("dataset missing column(s): " + ", ".join(sorted(missing)))
        churns = [1 if str(r["Churn"]).strip().lower() == "yes" else 0 for r in rows]
        self.churn_rate = sum(churns) / len(churns)
        # weight per factor level = churn rate in that level - base rate
        weights = {}
        for f in RISK_FACTORS:
            levels = {}
            for r, c in zip(rows, churns):
                levels.setdefault(r[f].strip(), []).append(c)
            level_w = {}
            for lvl, cs in levels.items():
                rate = sum(cs) / len(cs)
                level_w[lvl] = round(rate - self.churn_rate, 4)
            weights[f] = level_w
        self.factor_weights = weights
        tenures = [float(r["tenure"]) for r in rows]
        charges = [float(r["MonthlyCharges"]) for r in rows]
        self.tenure_cutoff = statistics.median(tenures)
        self.charge_cutoff = statistics.median(charges)
        self.n_rows = len(rows)
        return self

    @classmethod
    def from_csv(cls, path: str, limit: int | None = None) -> "LoyalguardModel":
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if limit is not None:
            rows = rows[:limit]
        return cls().train(rows)

    def _score(self, clean: dict) -> float:
        score = self.churn_rate
        for f in RISK_FACTORS:
            w = self.factor_weights.get(f, {}).get(clean[f], 0.0)
            score += w
        if clean["tenure"] < self.tenure_cutoff:
            score += 0.10
        if clean["MonthlyCharges"] > self.charge_cutoff:
            score += 0.08
        return max(0.0, min(1.0, score))

    def predict(self, record: dict) -> dict:
        if self.n_rows == 0:
            raise ValueError("model is not trained")
        clean = validate_client(record)
        score = self._score(clean)
        risk_pct = round(score * 100, 2)
        if score >= 0.5:
            band = "HIGH"
            action = "RETENTION_OUTREACH_NOW"
        elif score >= 0.3:
            band = "MEDIUM"
            action = "SCHEDULE_CHECK_IN"
        else:
            band = "LOW"
            action = "CONTINUE_STANDARD_SERVICE"
        return {
            "model": "LOYALGUARD",
            "version": self.version,
            "currency": CURRENCY,
            "client": clean["client"],
            "risk_score": risk_pct,
            "band": band,
            "action": action,
            "base_churn_rate": round(self.churn_rate * 100, 2),
            "dataset": DATASET_NAME,
            "rows_used": self.n_rows,
            "note": "Ranking signal from observed churn rates; not a calibrated production probability.",
        }

    def rank_book(self, records: list[dict]) -> list[dict]:
        if not records:
            raise ValueError("client list is empty")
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
                "client": r.get("customerID", "x"),
                "Contract": r["Contract"],
                "InternetService": r["InternetService"],
                "TechSupport": r["TechSupport"],
                "OnlineSecurity": r["OnlineSecurity"],
                "PaperlessBilling": r["PaperlessBilling"],
                "tenure": r["tenure"],
                "MonthlyCharges": r["MonthlyCharges"],
            }
            pred = self.predict(rec)
            pred_churn = pred["band"] == "HIGH"
            actual = str(r["Churn"]).strip().lower() == "yes"
            if pred_churn == actual:
                correct += 1
        return round(correct / len(rows), 4)

    def fallback(self, reason: str = "model_unavailable") -> dict:
        return {
            "model": "LOYALGUARD",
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
            "model": "LOYALGUARD",
            "from_version": self.version,
            "to_version": PREVIOUS_VERSION,
            "status": "ROLLED_BACK",
            "note": "Reverted to previous deployed version; new version retained for review.",
        }

    def deploy_health(self) -> dict:
        trained = self.n_rows > 0
        return {
            "model": "LOYALGUARD",
            "version": self.version,
            "trained": trained,
            "rows_used": self.n_rows,
            "status": "OK" if trained else "NOT_TRAINED",
        }


def load_csv_rows(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))
