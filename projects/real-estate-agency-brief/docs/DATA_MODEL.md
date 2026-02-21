# Data Model (Canonical, MVP)

## Entity: ListingSnapshot
- snapshot_date: date (required)
- source: string (required)
- source_website: string (required)
- source_listing_id: string (required)
- listing_uid: string (required, derived)
- url: string (required)
- captured_at: datetime (required)
- raw_payload_json: json (required; full scraped payload for replay/scoring experiments)
- raw_html_hash: string (nullable)

- city: string (required; phase1 expected Sofia)
- district: string (nullable)
- address_text: string (nullable)

- property_type: string (nullable)
- area_sqm: float (nullable)
- rooms: int (nullable)

- ask_price_eur: float (nullable)
- ask_eur_per_sqm: float (nullable, derived)

- first_seen_at: datetime (nullable)
- days_on_market: int (nullable, derived)

- previous_price_eur: float (nullable)
- price_change_eur: float (nullable, derived)
- price_change_pct: float (nullable, derived)

- contact_name: string (nullable)
- contact_phone: string (nullable)
- contact_email: string (nullable)
- agent_name: string (nullable)
- agency_office: string (nullable)
- agency_rep_id: string (nullable)

- dedupe_cluster_id: string (nullable)
- dedupe_confidence: float (nullable)

- action_label: enum [CALL NOW, FOLLOW UP, PUSH PRICE DISCUSSION, VERIFY DETAILS, IGNORE TODAY]
- action_reason: string (nullable)

## Entity: DailyKPI
- report_date: date (required)
- new_listings_today: int
- price_drops_today: int
- median_eur_sqm_target_zones: float
- median_days_on_market: float
- duplicate_rate_pct: float
- last_successful_refresh_time: datetime

## Entity: ComparatorAddress
- report_date: date
- metric_name: string
- address_value: float
- competitors_aggregate_value: float
- delta_value: float

## Entity: ComparatorMarket
- report_date: date
- market_total_active: int
- agency_active: int
- agency_market_share_pct: float
- agency_new_share_pct: float
- price_band_bucket: string
- listing_count: int
