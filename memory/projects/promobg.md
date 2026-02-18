# PromoBG Project

## Status: Active
**Last Updated:** 2026-02-18 (matching v3 — transliteration + n-grams)

## Overview
Price comparison website for Bulgarian supermarkets (Kaufland, Lidl, Billa).

## Repository
https://github.com/MartinPetrov8/promo_products_bg

## Key Work Done (2026-02-17)

### Frontend Fixes
- Fixed "Compare" button showing only 1 product (groups with missing products)
- Fixed cross-store filter logic (now validates actual product count)
- Fixed currency symbol (€ → лв) — NOTE: Bulgaria adopted Euro Jan 2026, лв no longer used. Display dual prices if stores do, otherwise Euro only.
- Added suffix stripping ("от свежата витрина", "различни видове", etc.)
- Added responsive price font size

### Pipeline Fixes
- Fixed export deduplication (best-confidence-wins when product in multiple groups)
- Fixed group validation (only export groups with 2+ products, 2+ stores)
- Integrated brand cache into daily_sync.py
- Added quantity extraction module

### Documentation Created
- docs/DATA_PIPELINE.md - Full architecture
- docs/DATA_QUALITY_REPORT.md - Current stats
- docs/PIPELINE_AUDIT.md - Bug findings
- docs/EDGE_CASES.md - Frontend issues

## Data Quality (as of 2026-02-17)
- 1,510 products in DB
- 80% have brands
- 0% have quantities (need re-sync)
- 91 valid comparison groups (was 217 broken)

## Known Issues
1. ~50% OCR failure rate for Lidl images
2. Quantities not yet applied (need to re-run sync)
3. Some false matches (different brands/sizes)

## Market Research (2026-02-17)

### Competitive Landscape
- **Shopko.bg** — most complete BG solution, AI + 75K products, ~1K users
- **znamcenite.bg** — uses Alexander Gekov's Price Barometer API
- **FoodPrice.bg** — government platform, only 30 items, delayed data
- ~7 active solutions total, none dominant yet

### Alexander Gekov's Price Barometer
- **Site:** prices.alexandergekov.com
- **Data:** 20K+ products from Lidl, Kaufland, Billa, Fantastico
- **Method:** Brochure OCR + object detection model + vision models
- **API:** Requires API key, rate-limited, attribution required, full data = paid
- **Source code:** NOT open source (checked GitHub — no price repo)
- **Verdict:** Can't piggyback. Our own scrapers are the way to go.
- **Only edge:** Has Fantastico (we don't yet)

### BG Market Context
- Feb 2025 boycott caused 28.8% revenue drop for major chains
- Prices higher than Germany despite 4x lower salaries — public fury
- 20% VAT on food doesn't help
- Clear demand, no dominant winner

### Monetization Research (pending)
- Sub-agent researching how grocery comparison sites monetize globally
- Key question: beyond affiliates, what works? (ads, data licensing, B2B, cashback)
- Bulgarian CPC is low (~€0.05-0.50 for grocery/retail niche)

## Product Images (2026-02-17)
- Source: znamcenite.bg (81 generic grocery images)
- Background removed with rembg (u2net model) - 81/81 success
- Stored as transparent PNGs in docs/images/products/
- Keyword mapping: data/image_mapping.json (157 keywords, 22 categories)
- Total size: ~14MB

## Matching v3 (2026-02-18)
- Added transliteration.py: Cyrillic↔Latin, 50+ brand aliases, product synonyms
- Combined scoring: 70% token Jaccard (with transliteration expansion) + 30% trigram n-grams
- Soft category gating (0.85x penalty instead of hard reject)
- Results: 96 → 169 matches (+76%), 90 valid comparison groups
- Nivea, Coca-Cola, Raffaello etc. now match across stores
- Known issue: Parkside false positives (same brand, different tool types)
- Known issue: Some Billa brands not extracted (e.g., Coca-Cola → NO_BRAND)

## Next Steps
1. **Find non-food category images** — znamcenite.bg fully scraped (82/82), but only covers food. Need source for: household, personal care, baby, laundry, frozen, pet food (~52% gap)
2. Fix Parkside false positives (add product-type check for tools/DIY)
3. Fix Billa brand extraction (Coca-Cola etc. showing NO_BRAND)
4. Re-run OCR for failed Lidl images
5. Add more brand aliases to transliteration.py as we find gaps
6. Add discount data scraping
7. Research: finalize monetization strategy
8. Consider adding Fantastico scraper

## 2026-02-18: Currency + Image Fixes
- Switched all display from лв to € (Bulgaria adopted Euro Jan 2026)
- Converted all 1,802 price fields from BGN to EUR (÷1.95583)
- Added last missing znamcenite.bg image: hlqb-dobrudja.png
- Confirmed: znamcenite.bg fully scraped (82/82 product images), no non-food coverage

## 2026-02-18: v3.2 Matching + Image Integration

### Matching v3.2 (c6eb1df)
- Implemented all subagent (Kimi+Sonnet) review recommendations
- Key fixes: brand-first early reject, product type conflict detection, aggressive noise stripping
- Fixed bugs: "питка" in "напитка" category matching, "illy"="или" false brand, "dove"="дов" false brand
- Added 25+ brand aliases (Heinz, Hochland, Suchard, Syoss, etc.)
- Added CPG type indicators (shower_gel, face_care, shaving, etc.)
- Results: 96→161 matches (+68%), 95 valid comparison groups
- Quality: 0 Parkside false positives, clean bottom-10 (all legitimate)

### Image Integration (efe356b)
- Expanded image_mapping.json: 130→232 keyword→image mappings
- Added category-based fallback images in frontend (28 categories)
- Product export now includes category field
- Coverage: 22%→62% (709 keyword + 221 category fallback)
- Remaining 38% are non-food (tools, kitchenware, sportswear) — emoji fallback
- Committed and pushed mapping to docs/data/ for GitHub Pages

### Next Steps
- Fresh data scrape to expand product catalog
- Consider sourcing non-food category icons
- Frontend polish (loading states, better mobile layout)
- SEO / Google indexing

### Frontend v2 Redesign (f360b2a)
- Spawned Kimi (research top 10 price comparison sites) + Sonnet (full redesign spec)
- Kimi analyzed: PriceRunner, Idealo, Trolley.co.uk, Prisjakt, Pazaruvaj.com, Kayak, Google Shopping
- Sonnet produced full spec: colors, typography, card layout, dark mode, CSS snippets
- Consensus: blue primary (#3b82f6), Inter font, pill search, dark mode, savings-first messaging
- Built v2.html preview with all recommendations implemented
- Live at: martinpetrov8.github.io/promo_products_bg/v2.html
- Martin reviewing — awaiting feedback before replacing index.html

### Image Mapping Audit (952427e)
- Spawned Kimi + Sonnet to audit all image mappings
- Found 64 substring false positives (e.g., "бира" in "листосъбирач" = beer for leaf blower)
- Fixed: switched to word-boundary regex matching in frontend JS
- Removed 26 wrong mappings, fixed category fallbacks (no more water bottles for shampoo)
- Both audits agreed on all fixes — 0 remaining issues
