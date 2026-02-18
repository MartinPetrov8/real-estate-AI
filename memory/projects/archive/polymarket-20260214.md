# Polymarket Scanner v4.1

**Status:** 🟢 Groq integration live (2026-02-08)  
**Repo:** github.com/MartinPetrov8/polymarket-bot  
**Local:** /host-workspace/polymarket-bot  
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

## Code Audit (2026-02-14)

Full audit: `memory/projects/polymarket-audit-2026-02-14.md`

**Critical Issues (3):**
1. Social scanner uses twitterapi.io instead of xAI x_search
2. Kimi consensus not integrated into main flow
3. Workspace files out of sync with production

**Action Plan:**
- Phase 1 (Today): Sync workspace, fix social scanner, integrate Kimi
- Phase 2 (This Week): Error alerting, clean dead code, .env config
- Phase 3 (Next Week): Position tracking, backtest framework, SQLite backup

## Next Steps

1. [x] ~~Fix signal spam~~ (done 2026-02-06)
2. [x] ~~Fix Twitter date parsing~~ (done 2026-02-10)
3. [x] ~~Fix schema mismatch~~ (done 2026-02-10)
4. [x] ~~Tune signal thresholds~~ (done 2026-02-10)
5. [x] ~~Code audit~~ (done 2026-02-14)
6. [ ] **Phase 1: Sync workspace + fix social scanner + integrate Kimi**
7. [ ] Weekly review on Sunday

---

## API Configuration (2026-02-14)

**Search API:** xAI x_search (replaced Brave - quota exceeded)
- Endpoint: `https://api.x.ai/v1/responses`
- Model: `grok-4-1-fast-reasoning` (required for tools)
- Tools: `[{"type": "x_search"}]`
- Key: `XAI_API_KEY`
- Advantage: Native Twitter/X access, no quota issues

**Usage:**
```bash
curl -s "https://api.x.ai/v1/responses" \
  -H "Authorization: Bearer $XAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "grok-4-1-fast-reasoning",
    "tools": [{"type": "x_search"}],
    "input": "Search X for [TOPIC]"
  }'
```

---

*Last updated: 2026-02-14 10:10 UTC*

## Weather Trading Bot (2026-02-14)

### Built Complete System
- **Files**: 8 Python modules (~1850 lines)
- **Strategy**: Ensemble forecast vs market price edge detection
- **Data**: Open-Meteo GFS (31 ensemble members, FREE)

### Key Components
1. `weather_openmeteo.py` - Ensemble forecast fetcher
2. `weather_markets.py` - Polymarket scanner
3. `weather_edge_v2.py` - Edge detection engine
4. `weather_trader.py` - Main trading bot

### Trading Rules (from GitHub research)
- Only buy cheap shares (<$0.15)
- Minimum 8% edge required
- 70%+ ensemble confidence
- Quarter-Kelly sizing, max 5% per trade
- A/B grade signals only

### Test Results (mock data)
- NYC 35-40°F: 50% edge @ $0.08
- Chicago >40°F: 84% edge @ $0.15
- Miami 70-75°F: 20% edge @ $0.10

### Next Steps
1. Martin adds private key to .env
2. Run `./run_weather.sh paper` to paper trade
3. After confidence, switch to `./run_weather.sh live`

### Sandbox Note
Polymarket API blocked from sandbox - must run from host network (cron or manual).
