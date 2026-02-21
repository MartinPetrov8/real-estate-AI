# Project Plan (Outcome-Driven)

## Sprint 0 — Alignment (today)
- [x] Lock 3 MVPs
- [x] Lock top-5 non-Address agency seed set
- [x] Lock user stories and scope
- [ ] Approve architecture + data model

## Sprint 1 — Data Foundation (2-3 days)
1. Build source adapters for Address + top 5 agencies + market baseline
2. Save daily raw snapshots
3. Normalize into canonical schema
4. Implement dedupe v1

### Sprint 1 Success
- Daily canonical table produced
- Dedupe cluster_id available
- Source-level refresh status visible

## Sprint 2 — MVP Outputs (2-3 days)
1. Build MVP1 comparator table (Address vs Top-5 competitors)
2. Build MVP2 market positioning table (Address vs market)
3. Build MVP3 morning action shortlist (Address + competitor opportunities)
4. Compute KPI strip

### Sprint 2 Success
- 3 MVP outputs generated from same dataset
- Actions and deltas reproducible daily

## Sprint 3 — Delivery Automation (1-2 days)
1. Write outputs to Google Sheet tabs
2. Generate 1-page morning brief
3. Schedule daily run before 08:30 Europe/Sofia

### Sprint 3 Success
- End-to-end daily delivery works unattended
- Report timestamp + health footer present

## Risks
- Source markup drift -> adapter breaks
- Duplicate false positives in similar units
- Missing fields on some agencies

## Mitigations
- Source health checks + retry
- Confidence-based dedupe
- Nullable schema + quality flags
