import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from noshowguard import NoshowguardModel, validate_booking

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "hotel_slice.csv")


def test_train_loads_rows():
    m = NoshowguardModel.from_csv(DATA)
    assert m.n_rows == 30
    assert 0.0 <= m.base_noshow_rate <= 1.0


def test_predict_returns_band():
    m = NoshowguardModel.from_csv(DATA)
    rows = list(csv.DictReader(open(DATA)))
    r = rows[0]
    out = m.predict({
        "booking": "B0",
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
    assert out["band"] in ("LOW", "MEDIUM", "HIGH")
    assert 0 <= out["risk_score"] <= 100
    assert out["currency"] == "EUR"


def test_validate_booking_rejects_bad_lead():
    import pytest
    with pytest.raises(ValueError):
        validate_booking({"booking": "x", "market_segment": "a", "deposit_type": "b",
                         "customer_type": "c", "lead_time": -1,
                         "previous_cancellations": 0, "total_of_special_requests": 0,
                         "adr": 10, "stays_in_weekend_nights": 1, "stays_in_week_nights": 1})


def test_rank_bookings_orders():
    m = NoshowguardModel.from_csv(DATA)
    rows = list(csv.DictReader(open(DATA)))
    recs = [{"booking": "B" + str(i), "market_segment": r["market_segment"],
             "deposit_type": r["deposit_type"], "customer_type": r["customer_type"],
             "lead_time": r["lead_time"], "previous_cancellations": r["previous_cancellations"],
             "total_of_special_requests": r["total_of_special_requests"],
             "adr": r["adr"], "stays_in_weekend_nights": r["stays_in_weekend_nights"],
             "stays_in_week_nights": r["stays_in_week_nights"]} for i, r in enumerate(rows)]
    ranked = m.rank_bookings(recs)
    assert len(ranked) == 30
    assert ranked[0]["risk_score"] >= ranked[-1]["risk_score"]


def test_accuracy_in_range():
    m = NoshowguardModel.from_csv(DATA)
    rows = list(csv.DictReader(open(DATA)))
    acc = m.accuracy_on(rows)
    assert 0.0 <= acc <= 1.0


def test_fallback_rollback_health():
    m = NoshowguardModel.from_csv(DATA)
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
