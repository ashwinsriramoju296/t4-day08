# ROTOGUARD report

Headline number: sample health score 3.471, band WATCH, on 30 committed rows.

Primary industry: Observability / Security (locked list position 46). Fused industries: Hardware / IoT / VLSI / Chip Design, Manufacturing.

## results.json
```json
{
  "model": "ROTAGUARD",
  "currency": "KWD",
  "rows_used": 30,
  "sample_asset": 1,
  "sample_cycle": 9,
  "sample_health_score": 3.471,
  "sample_band": "WATCH",
  "sample_action": "SCHEDULE_MAINTENANCE_WINDOW",
  "fleet_size": 30,
  "critical_count": 0,
  "watch_count": 9,
  "healthy_count": 21,
  "critical_share_pct": 0.0,
  "watch_or_above_share_pct": 30.0,
  "deploy_health": {"model": "ROTAGUARD", "version": "1.0.0", "trained": true, "rows_used": 30, "status": "OK"}
}
```

## pytest output
```
$ python -m pytest kuwait/tests -q
.......                                                                  [100%]
7 passed in 0.06s
```
7 tests, all passing.

## Notes
- CPU only, no GPU, no network at run time.
- All numbers come from the committed slice `data/cmapss_slice.csv` (30 rows).
- Condition index from sensor deviation only; not a remaining-useful-life claim.
