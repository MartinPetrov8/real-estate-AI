# Real Estate Price Matching Project

**Status:** Active
**Repo:** https://github.com/MartinPetrov8/real-estate-price-matching
**Live Site:** https://martinpetrov8.github.io/real-estate-price-matching/

## Purpose
Compare КЧСИ (Bulgarian court auction) prices vs market prices to find bargain properties.

## Key Rules (from Martin)
1. **DON'T cap/hide data** — Show actual values to expose bugs, don't make data "look better"
2. **DON'T make important decisions alone** — Ask before making significant changes
3. **Use Karpathy coding style** — Keep it simple, readable, no over-engineering
4. **Expose bugs, don't mask them** — High discounts (90%+) indicate data issues, not real deals
5. **🚨 MARKET DATA IS MANDATORY** — Never bypass market comparison. If scrapers fail, FIX THEM. This is the core value of the solution.

## Daily QA Checklist (MANDATORY)
Before any commit/deploy:
1. ✅ Run КЧСИ scraper (bcpea_v6.py)
2. ✅ **Run market scrapers** (imot.bg, alo.bg, olx.bg) — CANNOT SKIP
3. ✅ Verify market_listings.db has fresh data (<24h old)
4. ✅ Run export with market comparison
5. ✅ Verify deals.json has market_price_sqm populated
6. ✅ Check frontend renders comparisons correctly

**If market scraping fails → DEBUG AND FIX, don't bypass!**

## Architecture
- **Data source:** КЧСИ auctions scraped to `data/auctions.db`
- **Export:** `export_deals_fixed.py` → `deals.json`
- **Frontend:** Static HTML/JS served via GitHub Pages
- **Market comparison:** Only for apartments (not shops/garages)

## Database Schema (`data/auctions.db`)
```
auctions table:
- id, url, price_eur, city, neighborhood, address
- property_type (Bulgarian text)
- size_sqm, rooms
- is_partial_ownership (0/1)
- is_expired (0/1)
- auction_start, auction_end
```

## Known Issues (2026-02-11)
1. ✅ FIXED: Property type showing "апартамент" when DB has "Магазин"
2. ✅ FIXED: is_partial_ownership showing false when DB has 1
3. 🔴 ACTIVE: Auction countdown shows "NaN мин" — JS bug in app.js
4. 🔴 ACTIVE: Need comprehensive frontend QA

## Export Scripts
- `export_deals.py` — OLD, wrong schema (uses kchsi_properties)
- `export_deals_v2.py` — OLD, outputs to root
- `export_deals_v3.py` — Uses auctions.db, outputs to frontend/
- `export_deals_v4.py` — Uses auctions.db, outputs to frontend/
- `export_deals_fixed.py` — CURRENT, correct schema, outputs to root deals.json

## Lessons Learned
- **2026-02-12:** 🚨 **NEVER BYPASS MARKET COMPARISON.** If market scrapers fail, they must be fixed — not skipped. Market comparison is the ENTIRE VALUE of this project. Proceeding without market data defeats the purpose.
- **2026-02-11:** Don't cap discounts to hide bugs. Martin wants to see actual data issues.
- **2026-02-11:** Always check actual DB schema vs what export script expects.
- **2026-02-11:** Property types from DB: "Магазин", "Тристаен апартамент", etc. (Bulgarian, with capitals)

## Partial Ownership Detection
Patterns in address/description:
- `1/4 идеална част`, `½`, `1/2`, `една втора`
- These should NOT show market comparison discounts

## Next Steps
1. Fix "NaN мин" countdown bug in app.js
2. Comprehensive frontend QA
3. Improve scraper to capture more auction_end dates
4. **🚨 CRITICAL: Fix market data collection** — sites block automated requests

## Market Comparison Sources (OFFICIAL LIST)
**ONLY these three sites for market price comparison:**
1. **imot.bg** - Primary Bulgarian real estate portal
2. **alo.bg** - General classifieds with real estate
3. **olx.bg** - Major classifieds site

No other sources. These three are the standard.

## Market Scraping Troubleshooting Protocol
If market scrapers fail, follow these steps IN ORDER:

### Step 1: Diagnose
- Check which site(s) are failing
- Identify error type: CAPTCHA, 403, timeout, empty response, parsing failure
- Log the specific error

### Step 2: Try Playwright/Chromium
```bash
cd /host-workspace/real-estate-price-matching
python3 scrapers/market_browser_scraper.py
```
- Uses headless Chromium
- Simulates human-like navigation
- Handles JS-rendered content

### Step 3: If Playwright Fails
- Check if site structure changed (inspect manually)
- Update CSS selectors / parsing logic
- Try with `headless=False` to debug visually (if possible)

### Step 4: If Still Failing
- **ESCALATE TO MARTIN** - Do not proceed without market data
- Provide: which sites failed, error details, what was tried
- Ask: manual data paste, or investigate alternative approach

### Step 5: NEVER
- ❌ Never bypass market comparison
- ❌ Never commit/deploy without market data
- ❌ Never assume "it's fine without comparison"

**Without market data, the price comparison is useless. This must be solved.**
