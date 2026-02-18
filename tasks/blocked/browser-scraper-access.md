---
id: browser-scraper-access
status: blocked
priority: high
created: 2026-02-16
owner: cookie
project: promobg
tags: [infra, scraping]
blocked_reason: Need browser for JS-rendered prices on imoti.net/alo.bg
---
# Browser Access for Scrapers

## Problem
imoti.net and alo.bg need browser for JS-rendered prices.

## Options
1. Host-side scraper (Martin runs it)
2. Playwright in container
3. Browser relay via OpenClaw

## Next Steps
- [ ] Test Playwright availability in sandbox
- [ ] If blocked, ask Martin to run scraper on host

## Blocker
Sandbox browser not always available. Need to decide approach.
