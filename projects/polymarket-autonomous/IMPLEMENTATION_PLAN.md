# Polymarket Weather Bot — Implementation Plan

## Overview

Build an autonomous bot that:
1. Fetches NOAA weather forecasts for US cities
2. Compares forecasts to Polymarket temperature market odds
3. Identifies mispriced brackets (edge opportunities)
4. Places bets automatically (with configurable approval flow)

---

## Phase 0: Account & Wallet Setup (Martin's Tasks)

### What You Need to Provide

| Item | Why | How |
|------|-----|-----|
| **Polymarket account** | To trade on markets | Sign up at polymarket.com |
| **Dedicated wallet** | Bot needs private key access | Create NEW wallet (never use main wallet) |
| **USDC on Polygon** | Trading capital | Deposit via Polymarket or bridge |
| **Private key export** | Bot signs transactions | Export from wallet (MetaMask: Account Details → Export) |

### Recommended Setup

```
┌─────────────────────────────────────────────────────────┐
│  SECURITY ARCHITECTURE                                  │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Your Main Wallet (MetaMask/etc)                        │
│  └── DO NOT give me access to this                      │
│                                                         │
│  Bot Wallet (NEW, dedicated)                            │
│  └── Fund with $100-200 USDC only                       │
│  └── Private key stored in .env (gitignored)            │
│  └── Can be drained = only lose bot funds               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Step-by-Step

1. **Create new wallet** (MetaMask → Create Account, or use a fresh seed phrase)
2. **Fund it** with $100-200 USDC on Polygon
3. **Connect to Polymarket** at polymarket.com with this new wallet
4. **Set token allowances** (Polymarket prompts this on first trade)
5. **Export private key** and give to me securely (I'll store in `.env`, gitignored)

### What I Need From You

```bash
# These go in .env (never committed to git)
POLYMARKET_PRIVATE_KEY=0x...  # Bot wallet private key
POLYMARKET_FUNDER=0x...       # Bot wallet address (same address usually)
```

**Optional (for notifications):**
```bash
TELEGRAM_BOT_TOKEN=...        # If you want Telegram alerts (we already have this)
TELEGRAM_CHAT_ID=...          # Your chat ID for alerts
```

---

## Phase 1: Read-Only Scanner (No Trading Yet)

### Goal
Build the data pipeline and edge detection without any trading risk.

### Components

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   NOAA API       │────▶│  Weather Engine  │────▶│  Edge Detector   │
│   (free, no key) │     │  - Parse forecast│     │  - Compare odds  │
└──────────────────┘     │  - Get confidence│     │  - Score edge    │
                         └──────────────────┘     └────────┬─────────┘
                                                           │
┌──────────────────┐     ┌──────────────────┐              │
│  Polymarket API  │────▶│  Market Scanner  │◀─────────────┘
│  (read-only)     │     │  - Find weather  │
└──────────────────┘     │  - Get prices    │     ┌──────────────────┐
                         └──────────────────┘────▶│  Alert System    │
                                                  │  - Telegram msg  │
                                                  │  - Log to file   │
                                                  └──────────────────┘
```

### Files to Create

```
projects/polymarket-autonomous/
├── .env                    # Secrets (gitignored)
├── .gitignore              # CRITICAL: exclude .env
├── requirements.txt        # Dependencies
├── src/
│   ├── __init__.py
│   ├── noaa.py            # NOAA forecast fetcher
│   ├── polymarket.py      # Polymarket market scanner
│   ├── edge_detector.py   # Compare forecast vs odds
│   ├── alerts.py          # Telegram notifications
│   └── config.py          # Load env vars
├── scanner.py             # Main scanner script
└── logs/
    └── edges.jsonl        # Log all detected edges
```

### NOAA API (Free, No Key)

```python
# Example: Get forecast for NYC
import requests

# Step 1: Get grid point
lat, lon = 40.7128, -74.0060  # NYC
points = requests.get(f"https://api.weather.gov/points/{lat},{lon}").json()
forecast_url = points['properties']['forecast']

# Step 2: Get forecast
forecast = requests.get(forecast_url).json()
for period in forecast['properties']['periods']:
    print(f"{period['name']}: {period['temperature']}°{period['temperatureUnit']}")
```

### Target Cities

| City | Lat | Lon | Why |
|------|-----|-----|-----|
| New York | 40.7128 | -74.0060 | High volume markets |
| Los Angeles | 34.0522 | -118.2437 | Consistent markets |
| Chicago | 41.8781 | -87.6298 | Temperature swings |
| Miami | 25.7617 | -80.1918 | Stable, easy to predict |
| Phoenix | 33.4484 | -112.0740 | Extreme temps = wide brackets |
| Denver | 39.7392 | -104.9903 | Variable weather |

### Deliverables (Phase 1)
- [ ] NOAA fetcher working for 6 cities
- [ ] Polymarket scanner finding weather markets
- [ ] Edge detector comparing forecast vs market odds
- [ ] Telegram alert when edge > 10% detected
- [ ] Logging all edges to `logs/edges.jsonl`

### Timeline: 2-3 hours

---

## Phase 2: Paper Trading (Simulated Bets)

### Goal
Track what WOULD have happened if we traded detected edges.

### Implementation
```python
# When edge detected, log simulated trade
{
    "timestamp": "2026-02-14T15:30:00Z",
    "market": "NYC High Temperature Feb 15",
    "bracket": "45-46°F",
    "noaa_forecast": 45.2,
    "noaa_confidence": 0.85,
    "market_price": 0.12,
    "edge": 0.73,  # 85% - 12% = 73% edge
    "simulated_bet": 10.00,
    "outcome": null,  # filled after resolution
    "pnl": null
}
```

### Track Metrics
- Win rate
- Average edge captured
- ROI if we had traded

### Deliverables (Phase 2)
- [ ] Paper trade logging
- [ ] Resolution checker (did we win?)
- [ ] Daily P&L summary
- [ ] 1 week of paper trading data

### Timeline: 1 week of data collection

---

## Phase 3: Live Trading (Small Stakes)

### Goal
Start trading with real money, small positions.

### Trading Logic

```python
def should_trade(edge: float, confidence: float) -> bool:
    """
    Only trade when:
    - Edge > 15% (market price vs forecast)
    - NOAA confidence > 70%
    - Market has sufficient liquidity
    """
    return edge > 0.15 and confidence > 0.70

def position_size(edge: float, wallet_balance: float) -> float:
    """
    Kelly-inspired sizing (conservative):
    - Base: 2% of wallet
    - Scale up slightly for larger edges
    - Max: 5% of wallet per trade
    """
    base = wallet_balance * 0.02
    multiplier = min(edge / 0.15, 2.5)  # Max 2.5x for huge edges
    return min(base * multiplier, wallet_balance * 0.05)
```

### Safety Controls

| Control | Setting | Why |
|---------|---------|-----|
| Max position | 5% of wallet | Never blow up on one trade |
| Max daily loss | 15% of wallet | Stop if having bad day |
| Min edge | 15% | Only trade clear mispricings |
| Require approval | First week | You approve each trade via Telegram |

### Approval Flow (First Week)

```
Bot detects edge:
  → Sends Telegram: "🌡️ Edge found: NYC 45-46°F @ $0.12 (NOAA: 85%). Trade $10? [YES/NO]"
  → You reply YES or NO
  → Bot executes or skips

After trust is built:
  → Bot trades automatically
  → Sends Telegram: "✅ Bought NYC 45-46°F @ $0.12 for $10"
```

### Deliverables (Phase 3)
- [ ] Polymarket trading integration
- [ ] Telegram approval flow
- [ ] Position tracking
- [ ] Daily summary reports

### Timeline: 1-2 days to build, then live

---

## Phase 4: Autonomous Mode

### Goal
Bot runs 24/7 on cron, minimal oversight.

### Cron Schedule

```bash
# Check NOAA forecasts and scan markets
0 8,14,20 * * * cd ~/clawd/projects/polymarket-autonomous && python3 scanner.py

# Daily summary report
0 22 * * * cd ~/clawd/projects/polymarket-autonomous && python3 daily_report.py
```

### Monitoring Dashboard

Via Telegram daily:
```
📊 Weather Bot Daily Report (Feb 14)
━━━━━━━━━━━━━━━━━━━━━━━━━━
Trades: 4 | Wins: 3 | Win Rate: 75%
P&L: +$8.40 (ROI: 4.2%)
Wallet: $208.40 (+$8.40)

Open Positions:
• NYC 45-46°F @ $0.15 → resolves tomorrow
• Miami 78-79°F @ $0.22 → resolves today

Edge Alerts Skipped: 2 (low confidence)
━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Cost Estimate

| Item | Cost | Notes |
|------|------|-------|
| NOAA API | $0 | Free, no key |
| Polymarket API | $0 | Free to use |
| Polygon gas | ~$0.01/trade | Negligible |
| My time | $0 | Already here 🍪 |
| **Starting capital** | **$100-200** | Your risk capital |

---

## Risk Mitigation

| Risk | Mitigation |
|------|------------|
| Wallet drained (hack) | Use dedicated bot wallet with limited funds |
| NOAA forecast wrong | Only trade high-confidence forecasts (>70%) |
| Market illiquidity | Check liquidity before trading, skip thin markets |
| Bot bugs | Paper trade first, manual approval week |
| API changes | Monitor for errors, alert on failures |

---

## Next Steps

### You Do:
1. [ ] Create new Polygon wallet (bot-only)
2. [ ] Fund with $100-200 USDC
3. [ ] Connect to Polymarket, set allowances
4. [ ] Export private key
5. [ ] Send me the private key + address (I'll add to .env)

### I Do:
1. [ ] Create project structure with .gitignore
2. [ ] Build NOAA fetcher
3. [ ] Build Polymarket scanner
4. [ ] Build edge detector
5. [ ] Set up Telegram alerts
6. [ ] Paper trade for 1 week
7. [ ] Go live with your approval

---

## Questions Before We Start

1. **Starting capital?** $100, $200, or different?
2. **Risk tolerance?** Conservative (2% positions) or aggressive (5%)?
3. **Approval mode?** Manual approval first week, or trust me immediately?
4. **Notification preference?** This Telegram chat, or different?

Ready when you are! 🌡️🍪
