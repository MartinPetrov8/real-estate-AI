# Real Estate Price Matching Project

**Status:** ✅ Production
**Repo:** https://github.com/MartinPetrov8/real-estate-price-matching
**Live:** https://martinpetrov8.github.io/real-estate-price-matching/

<!-- Archived 2026-02-16: see archive/real-estate-20260216.md -->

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

## GitHub Sync Regression (2026-02-17)
**Problem:** Floor data (етаж) was working on Feb 15, but disappeared on Feb 17.

**Root Cause:** 
- Feb 15: Added floor extraction to bcpea_scraper.py and export_deals.py
- Feb 16: When adding alo.bg scraper, removed floor from export_deals.py query
- Changes NOT pushed — local was ahead of GitHub
- Feb 17: Martin noticed missing floors, I discovered regression

**What was lost:**
1. `floor` column removed from SELECT query in export_deals.py
2. Floor column missing from DB (new DB created without migration)
3. Deals.json pushed but without floor field

**Fix Applied:**
1. Restored floor to SELECT query and deal output
2. Added floor column to DB
3. Fixed regex to extract from description text (patterns: "ет.3", "етаж 3")
4. Re-scraped: 140/532 deals now have floor data

**⚠️ Lesson Learned:**
- GitHub is the single source of truth — ALWAYS verify sync
- Before debugging, check: `git status --short`
- Never assume local = deployed — check explicitly
- This applies to ALL projects, not just real-estate

## Pipeline Hardening (2026-02-19)
**Trigger:** Martin rightfully called out that the pipeline was "completing" even when market scraping failed. Silent failures = unacceptable.

**Changes:**
1. **market_scraper.py v6** — ScraperResults class tracks per-city per-source success/failure. If ANY source returns <5 listings for ANY city, exit code 1. No partial exports.
2. **daily_pipeline.sh** — Wrapper enforces all-or-nothing. Each step checked. Exit codes: 0=success, 1=scraper fail, 2=export fail, 3=git fail.
3. **Cron updated** — Uses pipeline wrapper, alerts Martin on any non-zero exit.

**Test results:** 1483 listings (6 cities, all sources ✓), 513 deals exported, git pushed.

**⚠️ LESSON:** A pipeline is ONLY complete when every step succeeds. Partial = failure. When anything fails, investigate root cause — don't just log "failed" and move on.
