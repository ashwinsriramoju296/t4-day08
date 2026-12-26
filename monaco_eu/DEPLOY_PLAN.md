# NOSHOWGUARD — Monaco serviced-residence (apart-hotel) operator

## Client archetype
Monaco serviced-residence (apart-hotel) operator (sector archetype only; no real company named).
Primary industry: GenAI (locked list position 48).
Fused industries: Hotel, E-Commerce.
- Hotel: the serviced residence is a hotel-style accommodation asset.
- E-Commerce: bookings flow through an online booking engine.
Country: Monaco/EU. Currency: EUR.

## Problem
No-shows and late cancellations leave units empty. Booking data exists but no single risk number per booking. Overbooking and deposit rules are applied by habit.

## Data
Kaggle Hotel Booking Demand, Jesse Mostipak, original Antonio, Almeida, Nunes, Data in Brief Vol 22, 2019. Committed slice: `data/hotel_slice.csv`, 30 rows (full set 119,390 rows; see MANIFEST.md and fetch_data.py). All numbers come from the committed slice.

## Architecture
- `noshowguard.py`: learns base no-show rate and lead-time cutoff from the committed slice; predicts a 0-100 risk score, band (LOW/MEDIUM/HIGH), action.
- `demo.py`: trains on the slice, ranks a booking book, writes `results.json` including holdout accuracy.
- CPU only, no GPU, no network at run time.

## Rollout
- Phase 0 (week 0): scoping with reservations lead; agree 10 input fields and bands. Go/no-go: signed field map.
- Phase 1 (weeks 1-2): shadow mode; reservations keeps current process, also calls service; log disagreements. Go/no-go: disagreement rate under 25%.
- Phase 2 (weeks 3-4): live advisory; risk score on the booking card; deposit rule change only after human check. Go/no-go: 80% of high-risk bookings actioned within 24 hours.
- Phase 3 (weeks 5-6): integration; booking engine calls service on save; decision writes back. Go/no-go: zero data leaving the EU network.
- Phase 4 (weeks 7-8): handover; train two agents and one IT contact; review ROI with operator figures. Go/no-go: team uses service for all new bookings.

## Rollback plan
Revert to previous deployed version (noshowguard.rollback()); new version retained for review. On model unavailability, fall back to MEDIUM band and defer-and-log (noshowguard.fallback()).

## Owner per step
- Scoping and field map: forward deploy manager.
- Shadow run and disagreement log: reservations analyst.
- Live advisory: reservations lead.
- Integration: IT contact.
- Handover and training: forward deploy manager.

## Success metric
Share of no-shows that were in the HIGH band at least 48 hours before arrival. Target 75%.

## Governance and safety
Must never do: auto-cancel a booking; auto-charge a card; send guest data off the EU network; claim a revenue forecast from the risk band.
Human approves: every deposit requirement; every overbooking decision; every threshold change.
Logged: every prediction with timestamp, booking, risk score, band, action, base rate, override reason.

## Expansion and revenue (months 1-3)
- Month 1: single property, EUR 3,500 setup + EUR 700/month. Unlock metric: 80% of high-risk bookings actioned within 24 hours.
- Month 2: second property in group, EUR 2,000 setup. Unlock metric: disagreement rate under 15% for 4 weeks.
- Month 3: channel-manager integration, EUR 400/month. Unlock metric: reservations lead signs expansion letter.

## Creative asset
See `creative_asset.md` (120+ words).

## Thinking skills
See `SKILLS.md`.
