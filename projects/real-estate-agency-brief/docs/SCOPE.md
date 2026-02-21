# Scope and Project Type

## Project Type Detection
- [x] HAS_DATABASE
- [x] HAS_SCRAPER
- [x] HAS_API (light/internal output API optional)
- [ ] HAS_FRONTEND (not in MVP phase 1)
- [x] DATA_PIPELINE
- [ ] SIMPLE_SCRIPT

## MVP Deliverables (Locked)
1. **MVP 1: Address vs Top-5 Competitors Comparator**
   - Output: daily table + 3 insights
2. **MVP 2: Address vs Market Positioning**
   - Output: daily market snapshot + 3 actions
3. **MVP 3: Morning Action Board (Address + Competitor Opportunities)**
   - Output: top 20 execution list with action labels

## Data Scope (Phase 1)
- Geography: Sofia city
- Listing intent: Sale only
- Sources:
  - Address (primary lens)
  - Top 5 non-Address agencies: Олимп-ЮВ, Луксиммо, Юник Естейтс, Имотен Център, Стоунхард София
  - imot.bg baseline market stream for market-level metrics
- Data capture policy:
  - Store all scraped fields for each listing (do not throw away source attributes)
  - Persist contact details when available (contact name, phone, rep/team metadata)
  - Keep raw source payload per listing/version for future scoring experiments

## Delivery Scope
- Primary: Google Sheet dashboard (tabs: daily_listings, morning_shortlist, kpi_daily)
- Secondary: 1-page daily brief (Google Doc/PDF style format)
- Cadence: daily, by 08:30 Europe/Sofia

## Non-Goals
- Rent pipeline in phase 1
- Automated negotiation workflows
- Public posting/marketing automation

## Gate to Start Build
- [x] MVP definitions agreed
- [x] Top-5 agency seed set selected
- [ ] Architecture approved
- [ ] Sprint 1 plan approved
