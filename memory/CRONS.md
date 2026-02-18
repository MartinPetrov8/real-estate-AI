# Active Crons

Single source of truth for all automated cron jobs.

*Last updated: 2026-02-09*

---

## Summary Table

| Name | Schedule | Purpose | Status |
|------|----------|---------|--------|
| Polymarket Hourly | `5 * * * *` | Data capture + anomaly detection | ✅ Active |
| Polymarket Bi-Hourly | `10 */2 * * *` | Full scan + Kimi consensus | ✅ Active |
| Flight Monitor | Daily 08:00 EET | SOF→BUD price drop alerts | ✅ Active |
| End-of-Day Reflection | Daily 22:00 EET | Capture daily memories | ✅ Active |
| Weekly Consolidation | Sun 10:00 EET | Consolidate logs to MEMORY.md | ✅ Active |
| Nightly Build | `0 1 * * *` | Autonomous improvements | ✅ Active |

---

## Polymarket Scanner

### Hourly Data Capture
- **Schedule:** `5 * * * *` (every hour at :05)
- **Command:** `python3 src/main.py fast`
- **Purpose:** 
  - Capture market snapshots (price, volume, orderbook)
  - Detect 5 signal types (liquidity spikes, imbalances, etc.)
  - Two-tick confirmation (signals must persist 2 hours)
- **Outputs:** SQLite DB updates, anomaly flags

### Bi-Hourly Full Scan
- **Schedule:** `10 */2 * * *` (every 2 hours at :10)
- **Command:** `python3 src/main.py cron`
- **Purpose:**
  - Filter confirmed (2-tick) signals only
  - Kimi research + probability estimation
  - Calculate edge vs market price
  - Alert if edge ≥15% + HIGH confidence
- **Outputs:** Trade alerts, opportunity log

### Files
- Main: `polymarket-bot/src/main.py`
- DB: `polymarket-bot/data/polymarket.db`
- Journal: `polymarket-bot/TRADE_JOURNAL.md`
- Positions: `polymarket-bot/POSITIONS.md`

---

## Travel Monitoring

### Flight Price Monitor
- **Schedule:** Daily 08:00 EET (GMT+2)
- **Route:** SOF → BUD
- **Dates:** Jun 11-16, 2025
- **Baseline:** €198
- **Trigger:** Alert if price drops >5% (< €188)
- **Files:** `flights/monitor.py`, `flights/config.json`

---

## Memory System

### End-of-Day Reflection
- **Schedule:** Daily 22:00 EET
- **Purpose:** Capture daily memories before session ends
- **Action:** Write to `memory/YYYY-MM-DD.md`

### Weekly Consolidation
- **Schedule:** Sunday 10:00 EET
- **Purpose:** Consolidate daily logs into MEMORY.md
- **Action:** Summarize week, extract [decision], [lesson], [todo], [preference]

---

## Development

### Nightly Build
- **Schedule:** `0 1 * * *` (daily 1:00 AM UTC)
- **Purpose:** Autonomous improvements
- **Rules:**
  - No external API changes
  - No spending money
  - No config changes without approval
  - No destructive operations
- **Backlog:** `memory/nightly-build-ideas.md`
- **Log:** `memory/nightly-build-log.md`

---

## Quick Commands

```bash
# Check cron status (when gateway available)
openclaw cron list

# View Polymarket pending opportunities
python3 polymarket-bot/src/main.py pending

# Manual Polymarket scan
python3 polymarket-bot/src/main.py fast

# Check flight prices
python3 flights/monitor.py
```

---

## Adding New Crons

1. Test manually first
2. Add to this file
3. Use `openclaw cron add` with proper schedule
4. Set `sessionTarget: main` for systemEvent, `isolated` for agentTurn
5. Document in HEARTBEAT.md if needs routine checking

---

## See Also

- `HEARTBEAT.md` - Periodic checks I should do
- `memory/nightly-build-ideas.md` - Improvement backlog
- `memory/projects/polymarket.md` - Detailed Polymarket docs
