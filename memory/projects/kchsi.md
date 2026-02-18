# КЧСИ Scraper Project

**Status:** ✅ ACTIVE (via "КЧСИ Daily Pipeline" cron)
**Last Updated:** 2026-06-18

## Current State
- Daily pipeline runs at 9AM Sofia time (cron `42b97908`)
- Incremental scrape + market data + export deals + git push
- Old standalone scraper (`kcsi-scraper/`, `BCPEA Daily Auction Scrape` cron) removed as redundant

## History
- Feb 7: Original scraper hung, marked BLOCKED
- Feb ~10-12: Rebuilt as full pipeline with incremental scrape
- Jun 18: Cleaned up old artifacts (stale cron, standalone scraper dir, blocked project status)
