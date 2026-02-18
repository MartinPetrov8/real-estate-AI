# Promo Products BG — Architecture Review & Fix Plan

## Executive Summary

**Review Date:** 2026-02-14
**Reviewed By:** Cookie (via Claude Opus)

### Critical Issues Found

| # | Issue | Severity | Impact |
|---|-------|----------|--------|
| 1 | **Lidl scraper parses CSS positions as prices** | 🔴 Critical | 46% of Lidl products have garbage prices |
| 2 | **Duplicate products in database** | 🟡 Medium | 570 duplicate store+name combos |
| 3 | **Billa discount_pct=100 with null old_price** | 🟡 Medium | Data integrity issue |
| 4 | **Matching too aggressive** | 🟡 Medium | Different products matched to same OFF barcode |
| 5 | **Low cross-store match rate** | 🟠 Low | Only 186/2780 products have cross-store links |

---

## Issue 1: Lidl Scraper — CSS Positions Parsed as Prices

### Root Cause

**File:** `services/scraper/scrapers/lidl_scraper.py` (lines 169-171)

```python
# BUG: This regex matches ANY "price":NUMBER in HTML
price_match = re.search(r'"price":([\d.]+)', chunk)
```

The Lidl category page HTML contains multiple `"price":` patterns:
- **Actual prices:** `"price": {"price": 10.22, "priceSecond": 19.99}`
- **CSS positions:** `"price": 1172` (pixel values)
- **Internal IDs:** `"price": 60` (page numbers)

The regex greedily matches the FIRST occurrence, which is often garbage.

### Evidence

```python
# HTML contains these patterns:
'"price":1172', '"price":1183', '"price":1281' ...  # NOT PRICES!

# Database shows:
369 products with price > 50€
363 of those are whole numbers (60, 61, 76, 87...)  # PAGE NUMBERS!
```

### Fix

**Option A: Use API-only scraping** (Recommended)
```python
# The Lidl gridboxes API returns clean structured data
# Only use: https://www.lidl.bg/p/api/gridboxes/BG/bg
# Disable category page HTML parsing entirely
```

**Option B: Fix the regex to match nested price object**
```python
# Match the actual price object structure
price_obj_match = re.search(r'"price":\s*\{\s*"price":\s*([\d.]+)', chunk)
```

**Option C: Add price validation**
```python
# Reject obviously garbage prices
if price_eur > 100 or (price_eur > 30 and price_eur == int(price_eur)):
    continue  # Skip - likely not a real price
```

### Priority: 🔴 P0 — Fix immediately

---

## Issue 2: Duplicate Products in Database

### Root Cause

**File:** `services/database/import_products.py`

The import script doesn't check for existing products with the same name. When scraping runs multiple times, duplicates accumulate.

### Evidence

```sql
SELECT s.name, p.name, COUNT(*) 
FROM store_products sp
JOIN products p ON sp.product_id = p.id
JOIN stores s ON sp.store_id = s.id
GROUP BY s.name, p.name
HAVING COUNT(*) > 1;

-- Results:
-- Lidl: "Бира" x8
-- Lidl: "Пижама" x8  
-- Kaufland: "AXE Дезодорант" x6
```

### Fix

1. **Add unique constraint:**
```sql
ALTER TABLE store_products ADD CONSTRAINT 
  unique_store_product UNIQUE (store_id, product_id, store_product_code);
```

2. **Upsert logic in import:**
```python
# Use INSERT OR REPLACE / ON CONFLICT
db.execute("""
    INSERT INTO store_products (store_id, product_id, store_product_code, ...)
    ON CONFLICT (store_id, product_id, store_product_code) 
    DO UPDATE SET updated_at = datetime('now'), ...
""")
```

### Priority: 🟡 P1 — Fix before next scrape run

---

## Issue 3: Billa discount_pct=100 with null old_price

### Root Cause

**File:** `services/scraper/scrapers/billa_scraper.py` (or similar)

Some products have `discount_percent` set but no `old_price`. This suggests:
1. Discount parsed from a badge/label, but old price not found
2. Data validation missing in import

### Evidence

```sql
SELECT COUNT(*) FROM prices 
WHERE discount_percent > 0 AND old_price IS NULL;
-- Returns: ~50 products
```

### Fix

**In import_products.py:**
```python
# Rule: If no old_price, set discount to 0
if not old_price_eur:
    discount = 0
```

**In export_frontend_data.py:** ✅ Already fixed

### Priority: 🟡 P1 — Already fixed in export, fix in import

---

## Issue 4: Matching Too Aggressive

### Root Cause

**File:** `scripts/matching_pipeline.py`

Token matching uses simple word overlap (Jaccard). This causes:
- "Портокали" (Oranges) matches same barcode as "Портокали XXL за фреш"
- Generic names like "Бира" (Beer) match wrong products

### Evidence

```sql
-- Products wrongly sharing same OFF barcode:
-- "Портокали" (regular) 
-- "Портокали XXL за фреш" (XXL for fresh juice)
-- Both matched to barcode 3800500330013
```

### Fix

1. **Add product variant detection:**
```python
def is_variant_match(name1, name2):
    # Check if names are variants (same base, different size/type)
    base1 = extract_base_product(name1)  # "Портокали"
    base2 = extract_base_product(name2)  # "Портокали"
    
    # If bases match but names differ significantly, treat as different products
    if base1 == base2 and similarity(name1, name2) < 0.85:
        return False
    return True
```

2. **Require higher confidence for generic names:**
```python
GENERIC_NAMES = {"Бира", "Пижама", "Бонбони", "Шоколад"}
if base_name in GENERIC_NAMES:
    min_confidence = 0.90  # Higher threshold
```

### Priority: 🟡 P1 — Improve matching quality

---

## Issue 5: Low Cross-Store Match Rate

### Analysis

- Total products: 2,780
- Matched to OFF: 1,446 (52%)
- Cross-store groups: 186 (6.7%)

### Root Causes

1. **OFF Bulgaria database is small** (~15K products)
2. **Many store-exclusive products** (private labels)
3. **Name variations** prevent matching

### Improvements

1. **Expand OFF matching with embedding search** ✅ Already done (Phase 2)
2. **Add direct store-to-store matching** (skip OFF)
```python
# Match Kaufland→Lidl→Billa directly by name similarity
# Don't require OFF barcode for comparison
```
3. **Normalize brand names:**
```python
BRAND_ALIASES = {
    "К-Класик": "K-Classic",
    "Милка": "Milka",
}
```

### Priority: 🟠 P2 — Enhancement

---

## Implementation Plan

### Phase 1: Critical Fixes (Today)
- [ ] Fix Lidl scraper: Disable HTML parsing OR fix regex
- [ ] Re-run Lidl scraper to get clean data
- [ ] Re-import products with price validation

### Phase 2: Data Quality (This Week)
- [ ] Add database constraints for deduplication
- [ ] Fix import script with proper upsert logic
- [ ] Add price validation rules

### Phase 3: Matching Improvements (Next Week)
- [ ] Add variant detection to matching pipeline
- [ ] Implement direct store-to-store matching
- [ ] Improve brand normalization

---

## Files to Modify

| File | Change |
|------|--------|
| `services/scraper/scrapers/lidl_scraper.py` | Fix regex OR disable HTML parsing |
| `services/database/import_products.py` | Add price validation, upsert logic |
| `scripts/matching_pipeline.py` | Add variant detection |
| `scripts/export_frontend_data.py` | ✅ Already fixed (dedup, price validation) |

---

## Quick Win: Re-scrape Lidl with API Only

```bash
# Edit lidl_scraper.py to comment out category page scraping
# Then re-run:
cd services/scraper
python -m scrapers.lidl_scraper

# This will give us ~25-50 clean products from API
# Better than 803 products with 46% garbage
```
