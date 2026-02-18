# Promo Products BG

**Status:** 🟢 Active
**Started:** 2026-02-11
**Repo:** https://github.com/MartinPetrov8/promo_products_bg

<!-- Archived 2026-02-13: see archive/promo_products-20260213.md -->

### Fixes Applied
- [x] Kaufland: JSON array parsing instead of regex context
- [x] Fixed 1859 product names in DB (were stale from initial import)
- [x] Kiwi test case: 3.89 лв (was 5.50 лв), valid 2026-02-16 to 2026-02-22 ✓

### Documentation Created
- `docs/STORE_SCRAPERS.md` - Architecture overview for all store scrapers
- Each store needs custom scraper due to different site structures

### Next Steps
- [ ] Audit Billa scraper with Martin's examples
- [ ] Apply same rigorous testing to Lidl
- [ ] OFF matching once all scrapers produce clean data

---

## 2026-02-13 Update (20:00 UTC)

### Scrapers Implemented
- **Lidl product scraper** - Ready, extracts BGN from HTML + size from keyfacts
- **Kaufland enhanced scraper** - Fixed EUR→BGN, parses complete JSON arrays

### Critical Discoveries
- **EUR vs BGN trap**: Both stores show `priceCurrency:"BGN"` in JSON but prices are EUR
- **Kaufland BGN**: Found in `prices.alternative.formatted.standard`
- **Lidl BGN**: Found in HTML `ods-price__value` class

### Database Cleaned
- 773 floating products deleted
- 1,232 duplicate store_products deleted
- 1,859 product names corrected
- Kiwi test: 3.89 лв ✓ (was 5.50 лв)

### BGN Coverage
| Store | Coverage |
|-------|----------|
| Kaufland | 1,886 ✓ |
| Lidl | 0 (ready to run) |
| Billa | 0 (blocked - Publitas) |

### Billa Blocker
Brochure is Publitas-hosted flipbook at view.publitas.com. Vue SPA, data loaded via JS. Need browser automation or Publitas API patterns.

### Commits
- `f1ac00f` - Lidl product scraper
- `12d36f8` - Lidl fixes (checkpoint, DB context, retry)
- `f3e1da4` - Kaufland infrastructure
- `d28a099` - Kaufland BGN extraction
- `1825428` - Kaufland JSON parsing fix
- `5672185` - Documentation (STORE_SCRAPERS.md)

---

## 2026-02-13 Night Session: Audit + Scraper Fixes

### Code Audit
3 independent audits (DeepSeek, Gemini, MiniMax) found 35-47 issues each. Consensus on critical problems.

### Fixes Applied
- Pickle → JSON (RCE vulnerability)
- Circuit breaker public methods
- Transaction rollback in all scrapers
- Price validation (0.01-10000)
- Lidl schema migration (normalized)

### Scraper Results
| Store | Scraped | Saved to DB |
|-------|---------|-------------|
| Kaufland | 1,979 | ✅ 1,830 BGN |
| Lidl | 12 | ✅ 12 BGN |
| Billa | 277 | ❌ JSON only |

### Commits
- `020d9d8` - Fix CRITICAL+HIGH audit issues
- `d9ea650` - Fix Lidl save_to_db normalized schema
- `0dd066b` - Add SCRAPER_STATUS.md

### Remaining Work
1. Lidl: Get URLs for all 713 products (sitemap scraper)
2. Billa: Add save_to_db() with EUR→BGN conversion
3. OFF matching once prices complete

---

## Project Rules

### 💸 No Paid API Without Approval (2026-02-13)
- **Never** call paid APIs (OpenAI, etc.) without explicit permission + cost estimate first
- Present the estimate, wait for go-ahead
- Incident: Used GPT-4 Vision for Billa OCR (~$0.15) without asking
# Promo Products - Bulgarian Grocery Price Comparison

**Status:** Active - Data quality improvements in progress  
**Started:** 2026-02-12  
**Repo:** `/host-workspace/promo-products/`  

## Overview
Bulgarian grocery price comparison system comparing promo products across Kaufland, Lidl, and Billa with OpenFoodFacts (OFF) data.

## Current Architecture
- **Scrapers:** Pull data from Bulgarian grocery chains
- **Cleaners:** Extract brand, size, normalize names
- **OFF Matching:** Match products against OpenFoodFacts database
- **Frontend:** GitHub Pages at martinpetrov8.github.io/promo-products

## Data Quality (as of 2026-02-13)
| Store | Price | Brand | Size | Barcode |
|-------|-------|-------|------|---------|
| Billa | 100% | 76 brands | 80% | 5% |
| Lidl | 8% ⚠️ | 32% | 36% | 0% |
| Kaufland | 51% | 242 brands | 24% | 7% |

## Key Decisions
- **2026-02-13:** Match by normalized name, not product codes (codes differ between scrapers)
- **2026-02-13:** Extract "За 1 кг" patterns BEFORE stripping names
- **2026-02-13:** Include piece counts (бр.) in size extraction

## Key Learnings
- **2026-02-12:** Download OFF reference data FIRST (~15K Bulgarian products), don't query per-item
- **2026-02-13:** Lidl sitemap-only approach misses 92% of prices; need product page fetching
- **2026-02-13:** Billa.bg is Vue SPA (unfeasible), ssbbilla.site is only viable source

## Technical Notes
### Kaufland
- 22+ fields in embedded JSON (discount, formattedOldPrice, loyaltyDiscount)
- NO EAN/barcode available
- Use JSON extraction from HTML, not CSS selectors
- `klNr` = article ID (2366 instances)

### Lidl
- JSON-LD on product pages has schema.org data
- Fields: sku, description, name, image, url, brand, offers.price
- Currently only 8% prices because using sitemap-only approach

### Billa
- ssbbilla.site = only viable source (maxed out at 80% size, 100% price)
- No further improvements possible

## Next Steps
1. [ ] Fix Lidl prices via JSON-LD scraping (8%→100%)
2. [ ] Fix Kaufland bad sizes (350,000ml type issues)
3. [ ] Proceed with OFF matching once data quality improves
4. [ ] Deploy enhanced version to GitHub Pages

## Commits
- `a370190` - Research: Deep website analysis for all 3 stores
- `d9cb725` - Billa cleaner implementation
- `fe6f594` - Lidl cleaner implementation
# Promo Products - Bulgarian Grocery Price Comparison

**Status:** Active - Data quality improvements in progress  
**Started:** 2026-02-12  
**Repo:** `/host-workspace/promo-products/`  

## Overview
Bulgarian grocery price comparison system comparing promo products across Kaufland, Lidl, and Billa with OpenFoodFacts (OFF) data.

## Current Architecture
- **Scrapers:** Pull data from Bulgarian grocery chains
- **Cleaners:** Extract brand, size, normalize names
- **OFF Matching:** Match products against OpenFoodFacts database
- **Frontend:** GitHub Pages at martinpetrov8.github.io/promo-products

## Data Quality (as of 2026-02-13)
| Store | Price | Brand | Size | Barcode |
|-------|-------|-------|------|---------|
| Billa | 100% | 76 brands | 80% | 5% |
| Lidl | 8% ⚠️ | 32% | 36% | 0% |
| Kaufland | 51% | 242 brands | 24% | 7% |

## Key Decisions
- **2026-02-13:** Match by normalized name, not product codes (codes differ between scrapers)
- **2026-02-13:** Extract "За 1 кг" patterns BEFORE stripping names
- **2026-02-13:** Include piece counts (бр.) in size extraction

## Key Learnings
- **2026-02-12:** Download OFF reference data FIRST (~15K Bulgarian products), don't query per-item
- **2026-02-13:** Lidl sitemap-only approach misses 92% of prices; need product page fetching
- **2026-02-13:** Billa.bg is Vue SPA (unfeasible), ssbbilla.site is only viable source

## Technical Notes
### Kaufland
- 22+ fields in embedded JSON (discount, formattedOldPrice, loyaltyDiscount)
- NO EAN/barcode available
- Use JSON extraction from HTML, not CSS selectors
- `klNr` = article ID (2366 instances)

### Lidl
- JSON-LD on product pages has schema.org data
- Fields: sku, description, name, image, url, brand, offers.price
- Currently only 8% prices because using sitemap-only approach

### Billa
- ssbbilla.site = only viable source (maxed out at 80% size, 100% price)
- No further improvements possible

## Next Steps
1. [ ] Fix Lidl prices via JSON-LD scraping (8%→100%)
2. [ ] Fix Kaufland bad sizes (350,000ml type issues)
3. [ ] Proceed with OFF matching once data quality improves
4. [ ] Deploy enhanced version to GitHub Pages

## Commits
- `a370190` - Research: Deep website analysis for all 3 stores
- `d9cb725` - Billa cleaner implementation
- `fe6f594` - Lidl cleaner implementation
