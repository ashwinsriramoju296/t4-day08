# LOYALGUARD — Bahrain retail bank subscriber retention

## Client archetype
Bahrain retail bank subscriber-retention desk (sector archetype only; no real company named).
Primary industry: Computer Vision (locked list position 47).
Fused industries: Telecommunication, Growth / Revenue Analytics.
- Telecommunication: the subscriber book follows telco-style churn patterns.
- Growth / Revenue Analytics: retention scoring protects recurring revenue.
Country: Bahrain. Currency: BHD.

## Problem
Subscriber churn is found after cancellation. No single risk number per subscriber per month. Retention spend is spread evenly instead of targeted.

## Data
Kaggle Telco Customer Churn (blastchar, IBM sample, 7,043 rows). Used as the subscriber churn benchmark. Committed slice: `data/telco_slice.csv`, 30 rows (full set 7,043 rows; see MANIFEST.md and fetch_data.py). All numbers come from the committed slice.

## Architecture
- `loyalguard.py`: learns base churn rate and per-factor churn-rate deltas from the committed slice; predicts a 0-100 risk score, band (LOW/MEDIUM/HIGH), action.
- `demo.py`: trains on the slice, ranks a subscriber book, writes `results.json` including holdout accuracy.
- CPU only, no GPU, no network at run time.

## Rollout
- Phase 0 (week 0): scoping with retention lead; agree 8 input fields and bands. Go/no-go: signed field map.
- Phase 1 (weeks 1-2): shadow mode; retention team keeps current process, also calls service; log disagreements. Go/no-go: disagreement rate under 25%.
- Phase 2 (weeks 3-4): live advisory; risk score on the subscriber card; outreach only after human check. Go/no-go: 70% of high-risk subscribers contacted within 5 days.
- Phase 3 (weeks 5-6): integration; CRM calls service on save; decision writes back. Go/no-go: zero data leaving the bank network.
- Phase 4 (weeks 7-8): handover; train two agents and one IT contact; review ROI with bank figures. Go/no-go: team uses service for all new cases.

## Rollback plan
Revert to previous deployed version (loyalguard.rollback()); new version retained for review. On model unavailability, fall back to MEDIUM band and defer-and-log (loyalguard.fallback()).

## Owner per step
- Scoping and field map: forward deploy manager.
- Shadow run and disagreement log: retention analyst.
- Live advisory: retention lead.
- Integration: IT contact.
- Handover and training: forward deploy manager.

## Success metric
Share of churned subscribers that were in the HIGH band at least 30 days before cancellation. Target 70%.

## Governance and safety
Must never do: auto-cancel or auto-renew a subscription; send subscriber data off the bank network; claim a calibrated production probability from the benchmark rates.
Human approves: every retention offer; every account change; every threshold change.
Logged: every prediction with timestamp, client, risk score, band, action, base rate, override reason.

## Expansion and revenue (months 1-3)
- Month 1: single retention desk, BHD 1,200 setup + BHD 240/month. Unlock metric: 70% of high-risk subscribers contacted within 5 days.
- Month 2: second product line (SME), BHD 900 setup. Unlock metric: disagreement rate under 15% for 4 weeks.
- Month 3: campaign tooling integration, BHD 300/month. Unlock metric: retention lead signs expansion letter.

## Creative asset
See `creative_asset.md` (120+ words).

## Thinking skills
See `SKILLS.md`.
