# Polymarket Scanner v4.1

**Status:** 🟢 Groq integration live (2026-02-08)  
**Repo:** github.com/MartinPetrov8/polymarket-bot  
**Local:** /host-workspace/polymarket-bot  
**Models:** Groq (consensus), Kimi (fallback)

---

## System Architecture

```
HOURLY (:05)          →  BI-HOURLY (:10 */2)
┌─────────────────┐      ┌─────────────────┐
│ Data Capture    │      │ Groq Consensus  │
│ • Fetch markets │      │ • Estimate prob │
│ • Save snapshot │      │ • Calc edge     │
│ • Detect signal │      │ • Alert if ≥15% │
│ • 2-tick confirm│      │                 │
└─────────────────┘      └─────────────────┘
```

**Why this split:**
- Hourly: Build data for two-tick confirmation (anomaly must persist 2h) — NO LLM
- Bi-hourly: Groq analysis on confirmed signals — FAST + CHEAP

**Architecture Change (2026-02-08):**
- **Before:** Kimi for both data capture AND consensus (expensive, slow)
- **After:** No LLM for data capture, Groq for consensus analysis (70-80% token savings)
- **Trade-off:** No Twitter validation (Groq lacks web search), but orderbook signals still primary edge

---

## Briefing Format (Updated 2026-02-10)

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

**Only Martin asks → only action delivered.**

---

## Alerting Policy

**ALERT Martin when:**
- ✅ New trade recommendation (≥15% edge + HIGH confidence)
- ✅ Position hits stop-loss or take-profit
- ✅ Scanner error needing attention

**DO NOT alert for:**
- ❌ Routine scans with no opportunities
- ❌ Low-confidence signals (< 15% edge)
- ❌ Status updates
- ❌ Explanations of rejected positions

---

## Current Positions (Updated 2026-02-08)

| Market | Direction | Invested | To Win | Current Value | P/L |
|--------|-----------|----------|--------|---------------|-----|
| Bitcoin $1M before GTA VI | NO | $49.99 | $96.15 | $49.52 | -0.9% |
| Trump out before GTA VI | NO | $49.99 | $104.17 | $49.48 | -1.0% |
| Iowa Governor 2026 | Rep YES | $50.00 | $110.00 | $48.95 | -2.1% |
| Avalanche Stanley Cup | YES | $20.00 | $88.32 | $19.56 | -2.2% |
| Lutnick leave admin 2027 | NO | $20.00 | $34.66 | $17.33 | -13.4% |

**Portfolio Value:** $441 (all positions slightly red)
**Total Invested:** ~$190

---

## Database

**Location:** `/host-workspace/polymarket-bot/data/polymarket.db`  
**Size:** ~2.9MB  
**Snapshots:** 2,831+

| Table | Records | Purpose |
|-------|---------|---------|
| market_snapshots_1h | 2,831 | Hourly price/volume/orderbook |
| social_signals_1h | 0 | Social scores (not capturing) |
| opportunities | varies | Trade candidates |
| scan_log | varies | Audit trail |

---

## Cron Jobs

| Name | Schedule | Model | Purpose |
|------|----------|-------|---------|
| Hourly Data | `:05 * * * *` | None | Fast scan, save snapshots (no LLM) |
| 2-Hour Full | `:10 */2 * * *` | Groq | Consensus + alert if opportunity |
| Twice-Daily Review | `0 9,21 * * *` | Kimi | Check scanner health (fallback) |

---

## Fixed Issues (2026-02-06)

✅ **Signal spam eliminated** — Was 109 signals/scan, now 14
- STEALTH trigger disabled without real social data
- Orderbook filter: min $500 depth, 10-90% price range
- db.get_social_composite returns -1 sentinel (not 0)

## Remaining Issues

1. **Social scanner is a stub** — Need real Twitter API integration
2. **Kimi consensus** — Needs validation on confirmed signals
3. **Two-tick confirmation** — Signals reset, need fresh data to confirm

**Kimi API status:** ✅ Working (fallback)
- Endpoint: `https://api.moonshot.ai/v1/chat/completions`
- Model: `moonshot-v1-8k` (fast, reliable)
- Has built-in web search (no Brave needed)
- Use when: Groq fails, need search validation

**Groq API status:** ✅ Working via proxy (2026-02-08)
- Host proxy: `ncat -lk 8888 --sh-exec "ncat api.groq.com 443"`
- Container connects via: `GROQ_BASE_URL=http://host.docker.internal:8888`
- Model: `llama-3.3-70b-versatile` (fast, cheap)
- Why proxy: Groq blocks datacenter IPs (Docker NAT), proxy routes through residential IP

## [decision] Twitter Signals Only (2026-02-06)
**Agreed:** Use Twitter/social signals for validation, NOT Brave Search API.
- Brave quota exceeded anyway ($10/month limit)
- Kimi has built-in search if needed (fallback only)
- Focus: orderbook divergence + Twitter sentiment

## [decision] Groq for Consensus Analysis (2026-02-08)
**Switched 2-hour scanner from Kimi to Groq:**
- **Cost savings:** ~70-80% reduction in token spend
- **Speed:** Groq is significantly faster than Kimi
- **Trade-off:** No built-in web search (skip Twitter validation, rely on orderbook)
- **Proxy required:** Due to Groq blocking datacenter IPs
- **Fallback:** Kimi still used for complex analysis or when Groq unavailable

---

## Methodology

**See:** `/host-workspace/polymarket-bot/METHODOLOGY.md`

**Entry:** 2-tick confirmed signal + Kimi consensus + ≥15% edge  
**Exit:** +15% TP / -20% SL / thesis invalidated  
**Size:** Max 5% per trade, 30% total exposure

**Deviation log in METHODOLOGY.md** — document when we break rules and why.

---

## Trade Journal

**See:** `/host-workspace/polymarket-bot/TRADE_JOURNAL.md`

**Purpose:**
- Log ALL trades (entry, exit, P/L)
- Weekly review to learn
- Track what works vs what doesn't

**Review cadence:** Every Sunday

---

## File Structure

```
/host-workspace/polymarket-bot/
├── src/
│   ├── main.py           # Orchestrator
│   ├── db.py             # Database
│   ├── market_scanner.py # Fetch markets
│   ├── signal_detector.py# Anomaly detection
│   └── social_scanner.py # Social signals
├── data/
│   └── polymarket.db     # SQLite
├── README.md             # GitHub docs
├── METHODOLOGY.md        # Strategy rules + deviations
├── POSITIONS.md          # Active positions
├── TRADE_JOURNAL.md      # All trades + P/L
└── LOG.md                # Scan history
```

---

## Lessons Learned

### What Works
- Cabinet confirmation markets (overreaction to headlines)
- Sports fundamentals (model-able, clear resolution)
- Narrative lag (24-48h before market catches up)

### What Doesn't Work
- Low liquidity (< $5K) — slippage eats edge
- Ambiguous resolution criteria
- Short-term event betting

### Key Insight
**Lutnick trade validated the strategy:** Headlines ≠ substance. Market overreacted to Epstein files, we faded it, won +75%.

---

## Completed Fixes (2026-02-10)

✅ **Twitter date parsing** - Fixed `recent_tweets` always being 0 → now correctly detects social activity  
✅ **Signal threshold tuning** - Increased imbalance 3:1 → 5:1, min_depth $500 → $1000  
✅ **Schema mismatch** - Fixed opportunity insert to match actual database schema  
✅ **Files synced** - All source files copied to workspace for version control  
✅ **KIMI_API_KEY present** - Key in .env, ready for consensus analysis

## Next Steps

1. [x] ~~Fix signal spam~~ (done 2026-02-06)
2. [x] ~~Fix Twitter date parsing~~ (done 2026-02-10)
3. [x] ~~Fix schema mismatch~~ (done 2026-02-10)
4. [x] ~~Tune signal thresholds~~ (done 2026-02-10)
5. [ ] Monitor next scan for Kimi consensus results
6. [ ] Weekly review on Sunday
7. [ ] Consider adding Perplexity position back

---

*Last updated: 2026-02-06 15:10 UTC*
