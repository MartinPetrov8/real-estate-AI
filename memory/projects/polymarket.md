# Polymarket Scanner v4.1

**Status:** 🟡 All positions closed (2026-02-14) — $112 bankroll, scanner active  
**Repo:** github.com/MartinPetrov8/polymarket-bot  
**Local:** /host-workspace/polymarket-bot  

<!-- Archived 2026-02-15: see archive/polymarket-20260215.md -->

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

## Alert Rules (2026-02-19)
- **ALWAYS notify Martin in Bot Topics 🤖 Telegram channel** when new trading opportunities found
- Silence only for routine scans with zero actionable opportunities
- Include: market name, price, direction, edge estimate, thesis (1-liner)
- Don't bury opportunities in morning briefings only — this channel is primary

---

*Last updated: 2026-02-19*
