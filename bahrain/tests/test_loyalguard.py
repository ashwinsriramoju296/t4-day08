import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from loyalguard import LoyalguardModel, validate_client

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "telco_slice.csv")


def test_train_loads_rows():
    m = LoyalguardModel.from_csv(DATA)
    assert m.n_rows == 30
    assert 0.0 <= m.churn_rate <= 1.0


def test_predict_returns_band():
    m = LoyalguardModel.from_csv(DATA)
    rows = list(csv.DictReader(open(DATA)))
    r = rows[0]
    out = m.predict({
        "client": r["customerID"],
        "Contract": r["Contract"],
        "InternetService": r["InternetService"],
        "TechSupport": r["TechSupport"],
        "OnlineSecurity": r["OnlineSecurity"],
        "PaperlessBilling": r["PaperlessBilling"],
        "tenure": r["tenure"],
        "MonthlyCharges": r["MonthlyCharges"],
    })
    assert out["band"] in ("LOW", "MEDIUM", "HIGH")
    assert 0 <= out["risk_score"] <= 100
    assert out["currency"] == "BHD"


def test_validate_client_rejects_bad_tenure():
    import pytest
    with pytest.raises(ValueError):
        validate_client({"client": "x", "Contract": "a", "InternetService": "b",
                        "TechSupport": "c", "OnlineSecurity": "d",
                        "PaperlessBilling": "e", "tenure": -1, "MonthlyCharges": 10})


def test_rank_clients_orders():
    m = LoyalguardModel.from_csv(DATA)
    rows = list(csv.DictReader(open(DATA)))
    recs = [{"client": r["customerID"], "Contract": r["Contract"],
             "InternetService": r["InternetService"], "TechSupport": r["TechSupport"],
             "OnlineSecurity": r["OnlineSecurity"], "PaperlessBilling": r["PaperlessBilling"],
             "tenure": r["tenure"], "MonthlyCharges": r["MonthlyCharges"]} for r in rows]
    ranked = m.rank_book(recs)
    assert len(ranked) == 30
    assert ranked[0]["risk_score"] >= ranked[-1]["risk_score"]


def test_accuracy_in_range():
    m = LoyalguardModel.from_csv(DATA)
    rows = list(csv.DictReader(open(DATA)))
    acc = m.accuracy_on(rows)
    assert 0.0 <= acc <= 1.0


def test_fallback_rollback_health():
    m = LoyalguardModel.from_csv(DATA)
    assert m.fallback()["status"] == "FALLBACK"
    assert m.rollback()["status"] == "ROLLED_BACK"
    assert m.deploy_health()["status"] == "OK"


def test_results_json_exists():
    path = os.path.join(BASE, "results.json")
    assert os.path.exists(path)
    with open(path) as f:
        d = json.load(f)
    assert d["rows_used"] == 30
    assert d["holdout_accuracy"] is not None
