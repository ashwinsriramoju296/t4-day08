import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rotoguard import RotoguardModel, SENSORS, validate_record

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "cmapss_slice.csv")


def test_train_loads_rows():
    m = RotoguardModel.from_csv(DATA)
    assert m.n_rows == 30
    assert m.medians and m.mads


def test_predict_returns_band():
    m = RotoguardModel.from_csv(DATA)
    rows = __import__("csv").DictReader(open(DATA))
    r = list(rows)[0]
    rec = {"asset": int(r["unit"]), "cycle": int(r["cycle"]),
           **{s: float(r[s]) for s in SENSORS}}
    out = m.predict(rec)
    assert out["band"] in ("HEALTHY", "WATCH", "CRITICAL")
    assert out["health_score"] >= 0
    assert out["currency"] == "KWD"
    assert out["note"].startswith("Condition index")


def test_validate_record_rejects_bad_asset():
    import pytest
    with pytest.raises(ValueError):
        validate_record({"asset": 0, "cycle": 1, **{s: 1.0 for s in SENSORS}})


def test_rank_fleet_orders():
    m = RotoguardModel.from_csv(DATA)
    rows = list(__import__("csv").DictReader(open(DATA)))
    recs = [{"asset": int(r["unit"]), "cycle": int(r["cycle"]),
             **{s: float(r[s]) for s in SENSORS}} for r in rows]
    ranked = m.rank_fleet(recs)
    assert len(ranked) == 30
    assert ranked[0]["health_score"] >= ranked[-1]["health_score"]
    assert all("priority_rank" in r for r in ranked)


def test_fallback_and_rollback():
    m = RotoguardModel.from_csv(DATA)
    fb = m.fallback()
    assert fb["status"] == "FALLBACK"
    rb = m.rollback()
    assert rb["status"] == "ROLLED_BACK"
    assert rb["to_version"] == "0.9.0"


def test_deploy_health():
    m = RotoguardModel.from_csv(DATA)
    h = m.deploy_health()
    assert h["status"] == "OK"
    assert h["trained"] is True


def test_results_json_exists():
    path = os.path.join(BASE, "results.json")
    assert os.path.exists(path)
    with open(path) as f:
        d = json.load(f)
    assert d["rows_used"] == 30
    assert d["sample_band"] in ("HEALTHY", "WATCH", "CRITICAL")
