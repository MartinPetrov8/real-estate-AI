# Real Estate Price Matching Project

**Status:** ✅ Production
**Repo:** https://github.com/MartinPetrov8/real-estate-price-matching
**Live:** https://martinpetrov8.github.io/real-estate-price-matching/
**API:** https://web-production-36c65.up.railway.app

## Overview
Compare КЧСИ (court-enforced) auction prices to market listings to find bargains.

## Current State (2026-02-16)

### Scrapers - ALL WORKING ✅
| Source | Method | Listings | Notes |
|--------|--------|----------|-------|
| imot.bg | requests | 178 | windows-1251 encoding |
| OLX.bg | **Playwright** | 179 | CAPTCHA bypass needed |
| BCPEA | requests | 1,114 | Court auctions |

### Email Alerts System (NEW)
| Component | Status | Location |
|-----------|--------|----------|
| Subscribe modal | ✅ Live | index.html + subscribe-modal.js |
| API server | ✅ Railway | app.py → web-production-36c65.up.railway.app |
| Email service | ✅ Resend | API key in Railway env vars |
| Alert sender | ✅ Ready | alerts/send_alerts.py |

### Automation (Crons)
- Market scraper: 6:00 AM Sofia
- КЧСИ scraper: 9:00 AM Sofia
- Pipeline: bcpea → market → olx_playwright → export → git push

## File Structure

```
real-estate-price-matching/
├── app.py                     # Flask API (Railway deployment)
├── Procfile                   # Railway start command
├── railway.toml               # Railway config
├── scrapers/
│   ├── market_scraper.py      # imot.bg (requests)
│   ├── olx_playwright.py      # OLX (Playwright)
│   └── bcpea_scraper.py       # КЧСИ auctions
├── alerts/
│   ├── api.py                 # Original API (copy)
│   ├── send_alerts.py         # Daily email sender
│   └── init_db.py             # Subscribers DB setup
├── data/
│   ├── auctions.db            # 1,114 auctions
│   ├── market.db              # 357 listings
│   └── subscribers.db         # Email subscribers
├── subscribe-modal.js         # Frontend subscribe form
├── index.html                 # Main site
└── styles.css                 # Styling
```

## Lessons Learned (2026-02-16)

### Scraping
1. **OLX requires Playwright** — CAPTCHA protection blocks requests since ~Feb 2026
2. **imot.bg encoding** — Must use `windows-1251`, not UTF-8
3. **OLX price format** — Shows "483228 лв. / 247071 €" — extract EUR after `/`
4. **Playwright browsers path** — Set `PLAYWRIGHT_BROWSERS_PATH` env var

### Railway Deployment
1. **Put app.py in root** — Railway looks for `main.py` or `app.py` in project root
2. **Use `python -m gunicorn`** — Direct `gunicorn` command fails with "not found"
3. **Generate domain manually** — Settings → Networking → Generate Domain
4. **Add env vars in service** — Click service card → Variables tab (not project settings)
5. **Procfile format** — `web: python -m gunicorn app:app --bind 0.0.0.0:$PORT`

### Frontend
1. **Property types need translation** — Data comes as "apartment", display as "Апартамент"
2. **Bell animation** — Use `transform-origin: top center` for realistic swing
3. **Match nav styling** — Don't use button, use `<a class="nav-link">` for consistency
4. **GitHub Pages caching** — Hard refresh (`Ctrl+Shift+R`) or incognito to see changes

### Email Alerts
1. **Resend free tier** — 3,000 emails/month, no credit card needed
2. **Double opt-in** — Required for GDPR, send verification email
3. **Sender domain** — Can use `onboarding@resend.dev` initially, add custom domain later
4. **CORS required** — Flask API needs `flask-cors` for cross-origin requests from GitHub Pages

## Environment Variables (Railway)
```
RESEND_API_KEY=re_xxxxx
SENDER_EMAIL=onboarding@resend.dev
SENDER_NAME=Изгоден Имот
SITE_URL=https://martinpetrov8.github.io/real-estate-price-matching
```

## Next Steps
- [ ] **FIX: Railway API 502** — gunicorn fix didn't work, need Martin to check deploy logs
- [ ] Test full subscribe flow end-to-end
- [ ] Buy domain (izgodenimot.bg) and configure in Resend
- [ ] Set up daily cron for send_alerts.py
- [ ] Add more OLX cities (Ruse, Stara Zagora)

## UI/UX Cleanup (2026-02-16)
Removed AI-generated feel:
- Stripped all emojis from filter pills, badges, footer, steps
- Shortened hero: "Търгове под пазарна цена"
- Fixed rating labels: "Отлична" (no "!"), "Слаба" (was "Неблагоприятна")
- Simplified step descriptions — less corporate-speak

**Lesson:** Excessive emojis, exclamation marks, and filler text scream "AI-generated." Professional UX is clean and direct.

## UX Design Principles

### Content Prioritization (ABC Rule)
**Always show high-value content first:**
- Items WITH price comparisons → TOP of list
- Items WITHOUT price comparisons → BOTTOM (or hidden)
- Only show low-value items if too few high-value items to fill the page

**Applied here:** Apartments with market data show first. Properties without comparisons (garages, land, etc.) only appear after good deals or if pagination needs filling.

**Why:** Users came to compare prices. Showing items without comparisons wastes their attention and reduces perceived value of the tool.
