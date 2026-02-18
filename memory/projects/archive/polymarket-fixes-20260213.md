# Polymarket Scanner - Fix Summary

**Date:** 2026-02-10  
**Status:** All critical fixes applied and synced to workspace

---

## Files Synced

Copied from `/host-workspace/polymarket-bot/` to `/workspace/polymarket-bot/`:
- ✅ `src/main.py` - Fixed opportunity storage (schema mismatch)
- ✅ `src/signal_detector.py` - Updated thresholds (5:1 imbalance, $1000 min depth)
- ✅ `src/social_scanner.py` - Fixed Twitter date parsing
- ✅ `src/kimi_consensus.py` - Consensus analysis module
- ✅ `src/market_scanner.py` - Market data fetcher
- ✅ `src/db.py` - Database utilities
- ✅ `db/schema.sql` - Database schema
- ✅ `.env` - API keys (has KIMI_API_KEY)

---

## Fixes Applied

### 1. 🔴 Twitter Date Parsing (CRITICAL)
**Problem:** Twitter API returns `'Tue Feb 10 06:20:41 +0000 2026'` but code expected `'2026-02-10T06:20:41'`
**Result:** `recent_tweets` always 0, all cascade states = 'NONE'

**Fix:** Updated parsing in `social_scanner.py:158`:
```python
tweet_time = datetime.strptime(created_at, '%a %b %d %H:%M:%S +0000 %Y')
```

**Verified:** Test now shows `recent_tweets: 20` and `cascade: ACTIVE`

---

### 2. 🟡 Signal Threshold Tuning
**Problem:** 22-28 signals confirmed per scan (too noisy)

**Fixes in `signal_detector.py`:**
- `'imbalance': 5.0` (was 3.0) - Require 5:1 ratio instead of 3:1
- `'min_depth': 1000` (was 500) - Require $1000 depth on both sides

**Expected result:** Fewer, higher-quality signals

---

### 3. 🟡 Schema Mismatch Fix
**Problem:** `main.py` tried to insert `cascade_state` into `opportunities` table (column doesn't exist)

**Fix:** Updated `store_opportunity()` call to match actual schema fields:
- Removed `cascade_state`
- Added proper field mapping
- Added `status: 'PENDING'`

---

### 4. 🔴 Missing KIMI_API_KEY
**Problem:** Kimi consensus never executed - key not in .env

**Fix:** Already present in workspace `.env`:
```
KIMI_API_KEY=sk-7pif4TxCRUqXEJQWqC7zPssQ9ZozxM6tFuL3JM8aBf9pEdMl
```

---

## Remaining Issues (Non-Critical)

### Scanner TIMEOUT (Intermittent)
- **Frequency:** ~1-2 times per day
- **Symptom:** Hangs at ~50/148 snapshots
- **Workaround:** Kill and restart
- **Proper fix:** Add per-market timeout handling (TODO)

### Kimi Consensus 0% Confidence
- **Status:** API key now present, needs testing
- **Action:** Monitor next bi-hourly scan for actual recommendations

---

## Next Steps

1. ✅ All files synced to workspace
2. ✅ All critical fixes applied
3. ⏳ Monitor next scan (06:10 UTC) for Kimi consensus results
4. ⏳ Verify signal count reduction (should be <10 confirmed vs 22-28)

---

## Briefing Rules (Updated)

From `memory/projects/polymarket.md`:

**Golden Rule:** No details unless recommending to OPEN a position or CLOSE an existing one.

**If action recommended:**
```
Open: [Market] @ [Price] | Edge: [X%] | Why: [1-line thesis]
Close: [Market] @ [Price] | P/L: [X%] | Why: [thesis invalid/take-profit/stop-loss]
```

**If no action:** 
- "No actionable opportunities."
- OR skip entirely

**NEVER include:**
- Why positions weren't chosen
- Signal analysis details
- Market statistics
- "Almost took this but..."
- Scanner calibration notes
