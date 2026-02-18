# Model Usage Tracker

Tracks AI API costs across all providers used by OpenClaw.

## Quick Commands

```bash
cd ~/workspace/projects/usage-tracker

# Scan today's gateway logs
python3 tracker.py scan

# Scan all available logs
python3 tracker.py scan-all

# Reports
python3 tracker.py report today
python3 tracker.py report week
python3 tracker.py report month
python3 tracker.py report 2026-02-18

# Filter by model or task
python3 tracker.py report week --model=opus
python3 tracker.py report month --task=research

# Quick summary
python3 tracker.py summary
```

## How It Works

1. **Source:** Parses OpenClaw gateway logs (`/tmp/openclaw/openclaw-YYYY-MM-DD.log`)
2. **Extraction:** Matches run start/end events to get model, provider, duration, tools used
3. **Classification:** Auto-classifies task type from tools used (research, coding, chat, etc.)
4. **Cost Estimation:** Uses duration-based token estimation × model pricing
5. **Storage:** JSONL files in `logs/usage-YYYY-MM-DD.jsonl`

## Cron

Daily report at 23:55 Sofia time → delivered to Bot Topics.

## Limitations

- Token counts are **estimated** from duration (gateway logs don't include actual token counts)
- Accuracy improves with more data points
- Gateway logs reset on container restart, so scan daily to preserve data
- Cost estimates are approximate — check provider dashboards for exact billing

## Task Types

| Type | Trigger |
|------|---------|
| research | web_search, web_fetch tools |
| browser | browser tool |
| coding | exec + Read/Write/Edit tools |
| automation | exec tool alone |
| scheduling | cron tool |
| memory | memory_search/memory_get |
| voice | tts tool |
| vision | image tool |
| orchestration | sessions_spawn |
| chat | no tools used |
| general | other tool combos |

## Files

- `tracker.py` — Main script
- `config.json` — Model pricing, paths
- `logs/` — JSONL usage data
- `daily-scan.sh` — Cron wrapper
