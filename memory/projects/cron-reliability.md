# Cron Reliability System

## Status: IN PROGRESS
## Created: 2026-02-20
## Owner: Cookie

---

## Problem Statement
Cron jobs fail overnight silently. Martin gets "X failed" notifications but no investigation or remediation happens automatically. When model changes happen (failover, migration), cascading failures go undetected for hours.

## Root Causes Identified (2026-02-20)

### 1. Timeout Mismatches
- Jobs were configured with timeouts calibrated for Kimi (fast, non-reasoning)
- Switched to DeepSeek R1 (reasoning model, 3-5x slower) without updating timeouts
- Result: Nearly every job timing out

### 2. No Auto-Remediation
- Cron Health Monitor exists but only alerts — doesn't fix anything
- No mechanism to: detect pattern → diagnose → fix → rerun
- The health monitor itself was timing out (60s timeout, ironic)

### 3. Model Switchover Chaos
- NVIDIA failover cron switched jobs to wrong models (`deepseek-chat` instead of `deepseek-r1`)
- Pipe syntax (`model1|model2`) not supported by OpenClaw
- No validation that model IDs are in the allowed list before switching

## Fixes Applied (2026-02-20)

### Immediate
- [x] All cron jobs switched to `openrouter/deepseek/deepseek-r1`
- [x] NVIDIA auto-failover disabled (caused more harm than good)
- [x] Timeouts increased across all jobs:
  - Simple script runners: 120s → 300s
  - Complex multi-step: 300s → 600s  
  - Heavy jobs (nightly build, security scan): → 900s
  - Health monitor: 60s → 180s

### Systemic (TODO)
- [ ] **Cron Health Monitor v2**: When failures detected, actually investigate:
  1. Check if model is valid/reachable
  2. Check if timeout was the issue (duration ≈ timeout)
  3. Auto-increase timeout by 50% on timeout failures
  4. Rerun failed jobs that were timeout-killed
  5. Only alert Martin for non-timeout failures
- [ ] **Pre-flight model check**: Before any model migration, test with one job first
- [ ] **Timeout auto-tuning**: Track p95 duration per job, set timeout to 2x p95
- [ ] **Morning Brief includes cron health**: Add overnight failure summary to morning brief

## Timeout Reference (DeepSeek R1)

| Job Type | Timeout | Example |
|----------|---------|---------|
| Simple bash script | 300s | Memory Archive, Git Sync |
| Script + reporting | 600s | Morning Brief, Usage Report, Stats |
| Multi-step pipeline | 900s | КЧСИ Pipeline, Nightly Build |
| Long-running agent work | 1800s | Overnight Work Queue |

## Monitoring

The Cron Health Monitor (6h) should catch failures. 
Key metric: `consecutiveErrors` — if >2, something systemic is wrong.

## Next Steps
1. Verify all jobs succeed with new timeouts (monitor over 24h)
2. Build Cron Health Monitor v2 with auto-remediation
3. Add cron health summary to Morning Brief template
