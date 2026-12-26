# LOYALGUARD report

Headline number: holdout accuracy 0.8333, 14 of 30 subscribers in HIGH band, on 30 committed rows.

Primary industry: Computer Vision (locked list position 47). Fused industries: Telecommunication, Growth / Revenue Analytics.

## results.json
```json
{
  "model": "LOYALGUARD",
  "currency": "BHD",
  "rows_used": 30,
  "base_churn_rate_pct": 36.67,
  "sample_client": "7590-VHVEG",
  "sample_risk_score": 100.0,
  "sample_band": "HIGH",
  "sample_action": "RETENTION_OUTREACH_NOW",
  "client_count": 30,
  "high_risk_count": 14,
  "medium_risk_count": 4,
  "low_risk_count": 12,
  "high_risk_share_pct": 46.67,
  "holdout_accuracy": 0.8333,
  "deploy_health": {"model": "LOYALGUARD", "version": "1.0.0", "trained": true, "rows_used": 30, "status": "OK"}
}
```

## pytest output
```
$ python -m pytest bahrain/tests -q
.......                                                                  [100%]
7 passed in 0.04s
```
7 tests, all passing.

## Notes
- CPU only, no GPU, no network at run time.
- All numbers come from the committed slice `data/telco_slice.csv` (30 rows).
- Ranking signal from observed churn rates; not a calibrated production probability.
