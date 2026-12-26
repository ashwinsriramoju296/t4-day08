# NOSHOWGUARD report

Headline number: holdout accuracy 0.5667, 15 of 30 bookings in HIGH band, on 30 committed rows.

Primary industry: GenAI (locked list position 48). Fused industries: Hotel, E-Commerce.

## results.json
```json
{
  "model": "NOSHOWGUARD",
  "currency": "EUR",
  "rows_used": 30,
  "base_noshow_rate_pct": 13.33,
  "sample_booking": "B0",
  "sample_risk_score": 60.33,
  "sample_band": "HIGH",
  "sample_action": "REQUIRE_DEPOSIT_OR_OVERBOOK_BUFFER",
  "booking_count": 30,
  "high_risk_count": 15,
  "medium_risk_count": 15,
  "low_risk_count": 0,
  "high_risk_share_pct": 50.0,
  "holdout_accuracy": 0.5667,
  "deploy_health": {"model": "NOSHOWGUARD", "version": "1.0.0", "trained": true, "rows_used": 30, "status": "OK"}
}
```

## pytest output
```
$ python -m pytest monaco_eu/tests -q
.......                                                                  [100%]
7 passed in 0.03s
```
7 tests, all passing.

## Notes
- CPU only, no GPU, no network at run time.
- All numbers come from the committed slice `data/hotel_slice.csv` (30 rows).
- Risk band from booking features; not a revenue forecast.
