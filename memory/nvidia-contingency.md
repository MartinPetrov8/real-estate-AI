# NVIDIA Kimi K2.5 — Contingency Plan

## Setup (2026-02-18)
- Switched all cron jobs from `openrouter/moonshotai/kimi-k2.5` → `nvidia/moonshotai/kimi-k2.5`
- Health check runs every 6h on **OpenRouter** (independent of NVIDIA)
- Savings: ~$5/month

## If NVIDIA Goes Down

### Quick Rollback (Cookie can do this)
Switch all crons back to OpenRouter Kimi:
```
For each cron job using nvidia/moonshotai/kimi-k2.5:
  → Update model to openrouter/moonshotai/kimi-k2.5
```

### Cron IDs to rollback (update this list when adding new crons):
- Polymarket Hourly: 5863fabd-c405-478b-a17b-53515966ea33
- Polymarket 2h Scan: 5c046141-071e-4ab9-b98e-a5408a28d03a
- Position Monitor: b97540bc-f663-4f7c-b4db-9f4202b1bb18
- КЧСИ Pipeline: 42b97908-51fa-4f92-8fb9-e7003d2d02c7
- Morning Brief Weekday: 4b55010f-891d-45ea-815a-36d375eb72e5
- Morning Brief Weekend: 0b67c718-c84e-4ec3-81b0-73305e09123a
- Nightly Build: 02d15cd5-7e48-4e8d-9923-414a37d349ed
- Overnight Work Queue: 81b07dff-092a-4303-b09d-85a1dcee17be
- End-of-Day Memory: 85bce142-dd5f-4bd8-9303-3178eeb90582
- Weekly Consolidation: 50abeae7-e386-4bc4-bf2f-1c34a7c672f2
- Moltbook Digest: 832236e2-482a-4ee6-884e-0a2cb6b121e5
- Memory Archive: 1593aca4-1939-4794-8ed2-4b0eae93fc8d
- Flight Price Check: f332a3cd-d26d-418a-a65a-5e4ec2674cf4
- PromoBG Scrape: 997d4e0e-63a1-4ca9-8b67-2f9215c55ed7

### Rate Limits (NVIDIA Free Tier)
- Unknown exact limits — monitor for 429 errors
- If hitting limits, split: high-frequency crons on OpenRouter, low-frequency on NVIDIA

## Health Check
- Cron: every 6h (0 */6 * * *)
- Script: /workspace/scripts/nvidia-health-check.sh
- Status file: /workspace/memory/nvidia-api-status.json
- Runs on OpenRouter (independent)
