# Real Estate Project — Pending Tasks (Pre-Launch)

**Updated:** 2026-02-18

## Must-Do Before Launch

- [ ] **Email notification service** — Deploy alerts/api.py to Railway, set RESEND_API_KEY env var, verify sender domain (DNS records)
- [ ] **Domain + hosting** — Buy domain (kchsi-sdelki.bg?), configure DNS, GitHub Pages custom domain, SSL cert (auto via GitHub)
- [ ] **Analytics** — Add Umami Cloud (free tier, 10K pageviews/mo) — one script tag, no cookies, GDPR-friendly
- [ ] **Privacy policy** — Required for GDPR/ЗЗЛД since collecting emails. Basic page with: what data, why, how to delete
- [ ] **Favicon + PWA manifest** — Professional touch, takes 5 min

## Nice-to-Have (Post-Launch)

- [ ] **Error monitoring** — Alert if cron scraper fails 3x consecutively
- [ ] **Sitemap.xml** — Auto-generate from deals for Google indexing
- [ ] **Sender domain verification** — Send from @kchsi-sdelki.bg instead of @resend.dev
- [ ] **Railway health check config** — Point to /health endpoint
- [ ] **og-image.png** — Currently referenced but may not exist, generate one

## Done (2026-02-18)
- [x] Production-ready scraper v5 (SIGTERM, checkpointing, logging, WAL)
- [x] Security audit x3 (MiniMax, Sonnet, Kimi) — all findings fixed
- [x] CORS, rate limiting, CSP, security headers
- [x] XSS hardening — all scraped data escaped
- [x] Open redirect protection
- [x] SEO meta tags, OG tags, robots
- [x] "Скоро" → "Изтичащи" label fix
- [x] Stale КЧСИ cron/files cleanup
