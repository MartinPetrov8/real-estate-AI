# Promo Products BG

**Status:** 🟢 Active
**Started:** 2026-02-11
**Repo:** https://github.com/MartinPetrov8/promo_products_bg

<!-- Archived 2026-02-13: see archive/promo_products-20260213.md -->

# ❌ WRONG - will get blocked!
import requests
response = requests.get(url)
```

## 🗄️ Database Architecture

**Schema:** `services/database/schema.sql`
**Module:** `services/database/`

### Tables

---

## Progress Update (2026-02-13)

### Research Complete ✅
Spawned 3 sub-agents to analyze store websites. Findings:

**Kaufland:** 22 JSON fields available, NO barcodes, use JSON extraction
**Lidl:** ALL products have prices via JSON-LD on individual pages
**Billa:** Already maxed out (80% size, 100% price)

### Cleaners Implemented ✅
- `billa_cleaner.py` - 80% size extraction
- `lidl_cleaner.py` - 36% size extraction
- `kaufland_cleaner.py` - 24% size extraction (some bad data)

### Current Data Quality
| Store | Products | Price | Brand | Size |
|-------|----------|-------|-------|------|
| Billa | 554 | 100% | 14% | 80% |
| Lidl | 876 | 8% | 32% | 36% |
| Kaufland | 2214 | 51% | 11% | 24% |
| **Total** | **3644** | | 16% | 35% |

### Blocking Issues
1. **Lidl prices** - Only 8% have prices (old data)
2. **Bad Kaufland sizes** - Some show 350,000ml (parsing errors)
3. **No descriptions** - 0% across all stores

### OFF Matching Viability
- Brand+size matching: ~20-30% of products
- Barcode matching: <7% (very few barcodes scraped)

### Next Steps
1. Implement Lidl JSON-LD scraper for prices
2. Fix Kaufland size parsing
3. Run OFF matching on products with brand+size
4. Deploy to GitHub Pages

## 2026-02-13 Session: Scraper Architecture & DB Fixes

### Key Discoveries
1. **EUR vs BGN Price Issue**: Both Kaufland and Lidl have `price` field in EUR, not BGN!
   - Kaufland BGN: `prices.alternative.formatted.standard`
   - Lidl BGN: HTML element `ods-price__value`

2. **Kaufland JSON Parsing**: Page has 44+ `"offers":[]` JSON arrays
   - Must parse ALL arrays and dedupe by `klNr`
   - Regex context windows don't work (prices get mixed up)
   - JSON parsing gives 100% accurate price matching

3. **Offer Dates**: `dateFrom`/`dateTo` fields contain offer validity
   - Rendered as "Ще откриеш тази оферта от X до Y"
   - Saved to `prices.valid_from` and `prices.valid_to`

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
