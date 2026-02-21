# Architecture (MVP Phase 1)

## Flow
Source Collectors -> Raw Store -> Normalizer -> Dedupe Engine -> KPI/Scoring -> Report Generator -> Google Sheet + Daily Brief

## Components

### 1) Source Collectors (Scrapers)
- One adapter per endpoint (Address + 5 agencies + market baseline)
- Input: source endpoint URL
- Output: raw listing records (JSON)
- Error handling: retry x3, source-level fail flag, continue partial pipeline with warning

### 2) Raw Store
- Append-only daily snapshots
- Input: raw records
- Output: partitioned raw tables/files by source/date
- Error handling: schema-lite write with ingestion timestamp always present

### 3) Normalizer
- Maps source-specific fields to canonical schema
- Input: raw records
- Output: `daily_listings` canonical rows
- Error handling: required-field validation + null tagging

### 4) Dedupe Engine
- Clusters likely same listing across sources
- Signals: normalized address, sqm band, price band, phone, title similarity
- Output: `dedupe_cluster_id`, duplicate flags
- Error handling: uncertain match -> keep separate + low-confidence tag

### 5) KPI + Scoring
- Computes 3 MVP outputs + top-strip KPIs
- Output tables:
  - comparator_address
  - comparator_market
  - morning_shortlist
  - kpi_daily

### 6) Delivery
- Writes Google Sheet tabs
- Produces 1-page morning brief
- Schedule target: complete before 08:30 Europe/Sofia

## Observability
- Run log per day
- Last successful refresh timestamp
- Source success/failure summary in report footer
