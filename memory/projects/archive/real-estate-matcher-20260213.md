# Real Estate Price Matching

**Created:** 2026-02-02
**Status:** 🟡 Live with Issues
**Live Site:** https://martinpetrov8.github.io/real-estate-price-matching/
**Repo:** https://github.com/MartinPetrov8/real-estate-price-matching

## Current State (2026-02-08)

### What's Built
- **КЧСИ Scraper** (`scrapers/bcpea_v4.py`): 754 auction listings with prices
- **Market Scrapers** (`scrapers/market_scraper.py`): imot.bg + OLX.bg + alo.bg
- **Comparison Engine**: City + size matching, bargain scoring
- **Web Interface**: Basic skeleton at `web/server.js`

### Data Volumes
| Source | Listings | Avg €/m² |
|--------|----------|----------|
| КЧСИ auctions | 754 | varies |
| OLX.bg | 853 | €1,627 |
| imot.bg | 79 | €2,262 |
| alo.bg | 34 | - |

### Matching Criteria
- **City**: Exact match (after cleaning "гр." prefix)
- **Size**: ±15 sqm tolerance
- **Type**: Apartments only (uses "САМОСТОЯТЕЛЕН ОБЕКТ" Bulgarian legal term)
- **NOT matched**: Neighborhood, rooms, floor

### Top Bargains Found
- Scores 90-98% below market
- Cities: Чепеларе, Свищов, various small towns
- Example: €9,208 for 81m² in Чепеларе (market €2,012/m²)

## Key Learnings

### Bulgarian Scraping Quirks
- **Property type detection**: Use "САМОСТОЯТЕЛЕН ОБЕКТ", "жилищен етаж", "жилище" — NOT "апартамент" (appears in dropdowns)
- **imot.bg encoding**: Windows-1251, use `iconv` or decode properly
- **imoti.net**: Heavily JS + Cloudflare blocked — skipped
- **Price extraction**: HTML entity decode needed (`&#160;` → space)

### Blocked Sites
- imoti.net: Cloudflare + heavy JS, would need Playwright on host
- Some market sites need browser automation

## Files
```
real-estate-price-matching/
├── scrapers/
│   ├── bcpea_v4.py          # Main auction scraper (use this)
│   ├── market_scraper.py    # All market sources combined
│   └── market_comparison.py # OLX-only version
├── data/
│   ├── auctions.db          # КЧСИ data + comparisons table
│   └── market.db            # Market listings
├── web/
│   └── server.js            # Express web UI
└── README.md
```

## Updates (2026-02-06 to 2026-02-08)

### GitHub Pages Deployment (Feb 8)
- Site live at: https://martinpetrov8.github.io/real-estate-price-matching/
- Moved frontend files to root (GitHub Pages only serves from / or /docs)
- Workflow file push failed (needs workflow scope on PAT token)

### Fixes Applied (Feb 6)
- **Neighborhood-aware price caps**: Lyulin €600-1200/m² (not city-wide €2400/m²)
- **Max discount cap**: 70% (nothing is 90% off)
- **Size filter**: 35-150 m² only (skip garages/fractional shares)
- Auto-push to GitHub after daily scrape enabled

### Current Issues (Feb 7-8)
1. **КЧСИ scrapers hang** - both bcpea_v4.py and bcpea_production.py timeout
   - Site accessible via curl but scrapers hang
   - May need timeouts or retry logic
2. **Field name mismatch** - app.js expected different fields than deals.json
3. **Partial ownership not handled** - КЧСИ sells fractional shares
4. **Insufficient market data** - Only 20 market listings
5. **Git credentials lost** - PAT not persisted (container restart?)

## Next Steps
1. [ ] Debug КЧСИ scraper hang (timeouts/retry logic)
2. [ ] Re-add GitHub PAT for auto-push
3. [ ] Fix field name mismatch in frontend
4. [ ] Handle partial ownership listings
5. [ ] Scrape more market data
6. Playwright scraper for imoti.net (host-side) - FUTURE
7. Daily cron to refresh data - FUTURE
8. Deploy to Hetzner (€3.49/mo recommended) - FUTURE
9. Alert system for new bargains - FUTURE

## Run Commands
```bash
# Scrape auctions
python scrapers/bcpea_v4.py

# Scrape market + compare
python scrapers/market_scraper.py

# View bargains
sqlite3 data/auctions.db "SELECT * FROM comparisons WHERE bargain_score > 50 ORDER BY bargain_score DESC"
```
