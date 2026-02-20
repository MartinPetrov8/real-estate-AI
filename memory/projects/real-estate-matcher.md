# Real Estate Price Matching

**Created:** 2026-02-02
**Status:** 🟡 Live with Issues
**Live Site:** https://martinpetrov8.github.io/real-estate-price-matching/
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

## Update 2026-02-20
- Bootstrapped new project and launched overnight all-agency scrape.
