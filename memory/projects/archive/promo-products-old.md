# Promo Products - Bulgarian Grocery Price Comparison

**Status:** Active - Frontend v2 deployed, scraper fixes pending  
**Started:** 2026-02-12  
**Repo:** https://github.com/MartinPetrov8/promo_products_bg  
**Live:** https://martinpetrov8.github.io/promo_products_bg/ (needs GitHub Pages setup)

## Lidl - COMPLETED ✅ (2026-02-14)

### What Worked
- **Search API** (`/q/api/search?category.id=X`) returns structured JSON
- **Category IDs**: 10071012-10071049 (food), 10068166-10068374 (non-food)
- **Price validation**: MAX_REASONABLE_PRICE=200€, MAX_SCHEMA_INDEX=100
- **Brochure products ARE on website** - no need for PDF/OCR scraping

### Lessons Learned
1. **Brochures are marketing wrappers** - same products available via API
2. **Discount validation catches garbage** - before: 420 products >70% off, after: 0
3. **URL regex matters** - typo caused 77% missing URLs
4. **Products with discounts = weekly offers** (188/496 products)

### Final Stats
- 496 products (274 food, 166 non-food)
- 188 with discounts (all 0-69% range)
- 5/5 sample validation passed

---

## Current State (2026-02-14 - End of Day)

### Match Rate: 66.6%
| Metric | Value |
|--------|-------|
| Total products scraped | 5,113 |
| Matched with OFF | 3,403 |
| After dedup | 2,780 |
| Cross-store groups | 186 |
| With valid discounts | 1,446 |

### Frontend v2 Features
- ✅ Unit price normalization (€/kg, €/L)
- ✅ Cross-store comparison modal (deduped by store)
- ✅ Nutriscore badges (A-E)
- ✅ Typeahead search suggestions
- ✅ Data freshness timestamp
- ✅ Bad price filtering (>150€ capped)
- ✅ Deduplication by store+name

## Known Issues (Scraper-Level)

### Lidl Scraper - FIXED (commit 8023952)
- ✅ Added `_validate_price_data()` with MAX_REASONABLE_PRICE=200, MAX_SCHEMA_INDEX=100
- ✅ Fixed URL regex typo (line 356): `r'^":"(/p/[^"]+)"'` → `r'^:"(/p/[^"]+)"'`
- **Before fix**: 803 products, 420 with >70% discount (garbage)
- **After fix**: 73 products, 0 with >70% discount (clean)
- MiniMax code review: 7/10 score

### Billa - COMPLETED ✅ (2026-02-14)
- **Fixed**: discount=100 from "100% Арабика" text (not real discount)
- **Solution**: Require % symbol, validate 1-70% range, require old_price
- **Stats**: 277 products, 203 with valid discounts (avg 30.1%)
- **Opus Audit**: 6.5/10 score - all critical/medium issues fixed:
  - Constants: `MAX_DISCOUNT_PCT=70`, `EUR_BGN_RATE=1.95583`, `EXCLUDED_NAME_TERMS`
  - Specific exception handling (no more bare `except:`)
  - Price sorting ensures `old_price > price` without positional assumptions
  - Logging for EUR→BGN conversions and out-of-range discounts

### OFF Matching Issues
1. **Threshold too low** (0.45) - Creates false groups
2. **Wrong grouping level** - Should match at store_products, not products
3. **Multiple products per barcode** - Different coffees get same OFF barcode

## Key Scripts
| Script | Purpose |
|--------|---------|
| `export_frontend_data_v2.py` | JSON export with dedup, validation |
| `phase2_embeddings_v2.py` | LaBSE matching (tuned thresholds) |
| `unit_price.py` | Parse quantities, calc €/kg |
| `size_normalize.py` | Normalize г→g, л→l |

## Git History (Feb 14)
- `0068c0f` - Fix frontend issues: deduplication, bad prices, typeahead
- `fa55e74` - Lower embedding threshold: 63.3% → 66.6%
- `b457dcb` - Frontend v2 with unit prices, cross-store

## Next Steps
1. [x] ~~Fix Lidl scraper~~ - DONE (commit 8023952)
2. [x] ~~Push Lidl scraper fix~~ - DONE 
3. [x] ~~Fix Billa scraper~~ - DONE (commit a0f711e + 7df88f1 audit fixes)
4. [x] ~~Validate/fix Kaufland scraper~~ - DONE (commit 7016ec6, 43eeef0)
5. [ ] Re-run full scraper pipeline with fixes
6. [ ] Re-import to database and re-export frontend data
7. [ ] **Frontend: Sort search results by store count (descending)** - more stores = higher rank
8. [ ] Enable GitHub Pages (deploy from /docs)

## Lessons Learned
- Token matching threshold 0.45 is too aggressive
- Export-level filtering is a safety net, not a fix
- Three code reviews (MiniMax/DeepSeek) all found same root causes
- Sub-agent model override blocked by config
