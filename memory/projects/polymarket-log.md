# Polymarket Bot Log

## 2026-02-02 16:17 UTC - CRON SCAN ERROR

**Status:** Scanner hang detected

**Issue:** Main scanner process hangs indefinitely at "Processing snapshots..." step
- Markets fetched: 2000
- Eligible markets: 204-205
- Hang location: `market_scanner.py scan_markets()` during snapshot loop

**Investigation:**
- Individual `capture_market_snapshot()` calls work fine (~25s for 202 markets)
- Database `store_snapshot()` works fine
- Loop with 20 markets + DB store works
- Full loop via `scan_markets()` hangs on first market

**Suspected cause:** 
- Possible database locking issue
- Possible blocking I/O in the loop context
- May need `db.close()` calls or connection pooling fix

**Action needed:** Manual investigation of `market_scanner.py` and `db.py` interaction
