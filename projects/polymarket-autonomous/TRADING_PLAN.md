# Polymarket Autonomous Trading Plan
*Compiled from X research — June 2026*

## Executive Summary

Based on X research, two strategies have proven edges for small wallets:
1. **Weather Markets** — Data edge via NOAA forecasts (highest ROI, lowest competition)
2. **15-Minute Crypto Markets** — Mean reversion after sharp BTC moves (faster, more volume)

Starting capital: Small USDC wallet ($100-500)

---

## Strategy 1: Weather Temperature Markets (PRIMARY)

### The Edge
Weather forecasts from NOAA/NWS are freely available and highly accurate 24-48h out. Polymarket temperature markets are inefficiently priced because:
- Retail traders don't check forecasts
- Bots with weather data dominate (one made $64K+)
- Tight 1° brackets create asymmetric payoffs

### Proven Results from X
- @AIexey_Stark: Found bot making **$64,000+** on weather, ~$100 position size
- @LunarResearcher: **$84 → $20,100** with ClawdBot weather strategy
- @gomtu_xyz: Two profiles generating consistent returns (then got drained — security lesson)

### Implementation
```
Market: "Highest temperature in [City] on [Date]"
Target: Tight 1° temperature brackets
Scale: $10-50 per position across multiple cities
Edge: Compare NOAA 24h forecast vs current market odds
```

### Data Sources
- **NOAA/NWS API**: https://api.weather.gov (free, no key needed)
- **Open-Meteo**: https://open-meteo.com (free, global coverage)
- Compare forecast confidence intervals to market implied probability

### Entry Logic
1. Fetch NOAA forecast for target city/date
2. Identify the most likely temperature bracket (forecast ± uncertainty)
3. Check Polymarket odds for that bracket
4. If market price < forecast probability - 10%, BUY
5. Average position: $10-20 per bet, spread across 5-10 cities

### Risk Management
- Max 10% of wallet per single market
- Diversify across multiple cities (NYC, LA, Miami, Chicago, etc.)
- Avoid markets resolving >48h out (forecast accuracy drops)

---

## Strategy 2: 15-Minute BTC Up/Down Markets (SECONDARY)

### The Edge
From @the_smart_ape (644 likes, building bot):
> "After a sharp market move, I got 10 UP shares at $0.37. A few seconds later, filled at full price."

The market is **bot-dominated** — theoretical probability models match within 1-5%. But sharp moves create brief mispricings.

### Market Structure
- **Resolution**: Every 15 minutes via Chainlink price feeds
- **Intervals available**: 15min, 1h, 4h, 1 day
- **Tokens**: BTC, ETH, SOL, XRP

### Mean Reversion Strategy
```
1. Monitor BTC price in real-time
2. When sharp move occurs (>0.5% in <2 min), odds swing hard
3. Buy the OPPOSITE direction at depressed prices ($0.30-0.40)
4. Price typically reverts, filling at $0.60-0.80 or resolving YES
```

### Entry Logic
1. Watch for BTC volatility spike (use Binance/Coinbase websocket)
2. When UP or DOWN drops to <$0.40 after sharp move, enter
3. Target: 50%+ gain on reversion or full $1 resolution
4. Max position: $20-50 per 15-min round

### Risk
- If trend continues, you lose the bet
- High frequency = need automation (manual is too slow)
- Competing with sophisticated bots (Jump, etc.)

---

## Strategy 3: News Arbitrage (OPPORTUNISTIC)

### The Edge
From @the_smart_ape:
> "After major updates, odds stayed wrong for hours. Sometimes 10-30% gap between price and reality."

Markets don't auto-update — they wait for traders to reprice.

### Implementation
1. Monitor news feeds (RSS, Twitter lists, Google Alerts)
2. When significant news drops, check related Polymarket
3. If odds haven't moved yet, enter before the crowd
4. Typical window: 30 min to 4 hours

### Example
> Market: "Will Trump acquire Greenland before 2027?"
> News: Major diplomatic development
> Market reaction: 4 hours delayed
> Edge: Enter during the lag

---

## Strategy 4: Cross-Platform Arbitrage (BONUS)

### The Edge
From @NexusOS_ai:
> "Kalshi implies 25% for Congress stock ban. Polymarket implies 14.2%. Spread: 10.8%."

### Implementation
1. Monitor same events on Polymarket vs Kalshi
2. When spread > 5%, buy cheap side
3. Wait for convergence or resolution
4. Requires capital on both platforms

---

## Technical Implementation

### Required APIs
```bash
# Polymarket (CLOB API)
# Docs: https://github.com/Polymarket/py-clob-client
pip install py-clob-client

# Weather
# NOAA: https://api.weather.gov/points/{lat},{lon}
# Open-Meteo: https://api.open-meteo.com/v1/forecast

# BTC Price (for 15-min strategy)
# Binance websocket: wss://stream.binance.com:9443/ws/btcusdt@trade
```

### Bot Architecture
```
┌─────────────────┐     ┌──────────────────┐
│  Data Feeds     │────▶│  Signal Engine   │
│  - NOAA API     │     │  - Weather model │
│  - BTC price    │     │  - Mean reversion│
│  - News feeds   │     │  - Arbitrage     │
└─────────────────┘     └────────┬─────────┘
                                 │
                        ┌────────▼─────────┐
                        │  Risk Manager    │
                        │  - Position size │
                        │  - Max exposure  │
                        └────────┬─────────┘
                                 │
                        ┌────────▼─────────┐
                        │  Polymarket API  │
                        │  - Place orders  │
                        │  - Monitor fills │
                        └──────────────────┘
```

### Cron Schedule (Autonomous)
```
# Weather markets — check twice daily
0 8,20 * * * python3 weather_scanner.py

# 15-min markets — continuous during trading hours
*/5 * * * * python3 btc_mean_reversion.py

# News arbitrage — triggered by news monitor
# (Event-driven, not cron)
```

---

## Risk Warnings (from X)

1. **@gomtu_xyz got DRAINED** — Security matters. Don't expose API keys, use separate wallets.

2. **@TradingNiel**: "Pure gambling, most will lose eventually."

3. **Bot competition is fierce** — You're playing against Jump and sophisticated quants.

4. **Liquidity risk** — Small markets can trap you.

---

## Recommended Starting Approach

### Phase 1: Weather (Week 1-2)
- Start with $100 USDC
- Pick 3-5 US cities with upcoming temperature markets
- Compare NOAA forecasts to market odds daily
- Manual execution first (learn the mechanics)
- Target: 5-10 small bets, track results

### Phase 2: Automate Weather (Week 3-4)
- Build simple Python bot:
  - Fetch NOAA → Compare to Polymarket → Alert if edge found
  - Manual approval for trades initially
- Scale to $200-300 wallet

### Phase 3: Add 15-min BTC (Week 5+)
- Once weather is stable, add mean reversion
- This requires faster execution (consider full automation)
- Keep separate wallet/tracking

---

## Success Metrics

| Metric | Target |
|--------|--------|
| Win rate (weather) | >60% |
| Win rate (15-min) | >52% |
| Max drawdown | <30% of wallet |
| Monthly ROI | 20-50% (realistic) |
| Position size | $10-50 avg |

---

## Sources & References

- @the_smart_ape — 15-min strategy, news arbitrage, polymarketnews.com
- @AIexey_Stark — Weather bot analysis ($64K profit)
- @LunarResearcher — ClawdBot weather returns ($84 → $20K)
- @lorden_eth — Weather bot discovery thread
- @securezer0 — AlertPilot for arbitrage metrics
- @0xTemuru — Market intervals reference

---

*Next step: Build weather scanner bot with NOAA integration*
