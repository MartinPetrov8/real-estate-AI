# Polymarket Scanner v4.1

**Status:** 🟢 Active  
**Repo:** github.com/MartinPetrov8/polymarket-bot  
**Local:** /host-workspace/polymarket-bot  

## Current Positions (Verified 2026-02-08)

| Market | Direction | Current Value | P/L |
|--------|-----------|---------------|-----|
| Bitcoin $1M before GTA VI | NO | $49.52 | -0.9% |
| Trump out before GTA VI | NO | $49.48 | -1.0% |
| Iowa Governor 2026 | Rep YES | $48.95 | -2.1% |
| Avalanche Stanley Cup | YES | $19.56 | -2.2% |
| Lutnick leave admin 2027 | NO | $17.33 | -13.4% |

**Portfolio:** $441 total

## Weather Trading Bot (NEW - Feb 14, 2026)

### System Overview
Complete weather prediction market trading system built in one day.

### Files Created (8 modules, ~1850 lines)
1. `weather_openmeteo.py` - Ensemble forecast fetcher
2. `weather_markets.py` - Polymarket weather market scanner
3. `weather_edge_v2.py` - Edge detection engine
4. `weather_trader.py` - Main trading bot
5. `weather_report.py` - Report generator
6. `weather_models.py` - Data models
7. `run_weather.sh` - Execution script
8. `.env.example` - Configuration template

### Strategy
**Ensemble forecast vs market price edge detection:**
- Data: Open-Meteo GFS (31 ensemble members, FREE)
- Resolution: 0.25° grid
- Update frequency: 6-hourly

### Trading Rules (from GitHub research)
- ✅ Only buy cheap shares (<$0.15)
- ✅ Minimum 8% edge required
- ✅ 70%+ ensemble confidence
- ✅ Quarter-Kelly sizing, max 5% per trade
- ✅ A/B grade signals only

### Test Results (mock data)
| Market | Signal | Edge | Price |
|--------|--------|------|-------|
| NYC 35-40°F | YES | 50% | $0.08 |
| Chicago >40°F | YES | 84% | $0.15 |
| Miami 70-75°F | NO | 20% | $0.10 |

### Usage
```bash
# Paper trading (recommended first)
./run_weather.sh paper

# Live trading (after confidence)
./run_weather.sh live
```

### Configuration Required
Martin needs to add to `.env`:
```
POLYMARKET_PRIVATE_KEY=your_private_key_here
```

### Sandbox Note
⚠️ Polymarket API blocked from sandbox — must run from host network (cron or manual execution).

## Scanner Algorithm v4

### Sequence
1. Hourly snapshots
2. Anomaly detection
3. 2-tick confirmation
4. Targeted social scan
5. Social 2-tick
6. Kimi consensus
7. Position monitoring

### Signals
- VOLUME_LIQUIDITY_DIVERGENCE
- ORDER_FLOW_DELTA
- Resolution weighting: closer markets get priority (sqrt formula)

### Cron Jobs Active
- **Hourly data capture:** `5 * * * *` - Fast scan via `main.py fast`
- **2-hour full scan:** `10 */2 * * *` - Full scan with Kimi consensus via `main.py cron`

## Technical Stack
- **Consensus:** Kimi (moonshot-v1-8k via api.moonshot.ai)
- **Alternative:** Grok-2 (if xAI unblocks)
- **Social:** Targeted scan only (not blanket)
- **Cost:** Kimi ~$0.30-1.20 per 1M tokens

## Known Issues
1. **2-hour scan timeout** - Started timing out Feb 9 at snapshot processing
   - Status: Needs investigation
2. **Consensus validation** - Was showing 0% confidence / PENDING
   - Status: Fixed with Kimi integration

## Kimi API Details
- **Endpoint:** `https://api.moonshot.ai/v1/chat/completions` (NOT .cn!)
- **Models:** `moonshot-v1-8k` (fast), `kimi-k2.5` (reasoning)
- **Lesson:** Derive trade actions from probability, don't trust model's action field

## Lessons Learned
1. **Verify positions from source** — Never assume memory is current
2. **Social scan should be targeted** — Only for confirmed anomalies
3. **Stealth signals want low social** — Don't blanket scan

## Next Steps

### Weather Bot
1. [ ] Martin adds private key to .env
2. [ ] Run `./run_weather.sh paper` for paper trading
3. [ ] Monitor for 1-2 weeks
4. [ ] Switch to live trading after confidence

### Scanner Fixes
1. [ ] Fix 2-hour scan timeout issue
2. [ ] Verify consensus is executing properly

---

*Last updated: 2026-02-14*
