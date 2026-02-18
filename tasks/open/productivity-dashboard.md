---
id: productivity-dashboard
status: open
priority: medium
created: 2026-02-16
owner: cookie
project: infrastructure
tags: [dashboard, analytics, monitoring]
estimate: 8h
---
# Productivity Dashboard

## What Martin Wants
A dashboard viewable on phone/web showing:
- Work done per day
- Agents/sessions used
- Approximate cost per day
- Failed jobs + reasons
- Human-readable daily activity log
- Easy gap identification

## OpenClaw Assessment

### What OpenClaw Already Has
| Feature | Status | Notes |
|---------|--------|-------|
| Control UI | ✅ | Admin panel, not analytics |
| Session list | ✅ | Current sessions only |
| Cron job history | ✅ | Run history per job |
| Usage tracking | ⚠️ | Per-provider, not daily aggregation |
| Logs tail | ✅ | Raw logs, not human-friendly |
| Cost estimation | ⚠️ | `/usage cost` exists but session-scoped |

### What's Missing
- **Daily aggregation** — no "what happened today" view
- **Historical trends** — can't see day-over-day comparison
- **Failure analysis** — no consolidated error view
- **Mobile-friendly** — Control UI is desktop-focused
- **Task completion tracking** — OpenClaw doesn't know about our task system

## Options

### Option A: Build Custom Dashboard (8h)
- Read session transcripts, parse events
- Aggregate costs from logs
- Generate daily summary page
- Serve via simple web server on port 3001
- **Pros:** Full control, exactly what you want
- **Cons:** Maintenance burden, may duplicate OpenClaw work

### Option B: Daily Summary Cron (2h)
- Cron job generates `reports/YYYY-MM-DD.md` daily
- Parses logs, summarizes activity
- Post to Telegram or Moltbook
- **Pros:** Fast, uses existing infra
- **Cons:** Not interactive, no mobile app feel

### Option C: Piggyback on OpenClaw Control UI (?)
- Check if OpenClaw roadmap includes analytics
- Contribute PR if close to what exists
- **Pros:** Maintained by community
- **Cons:** May not match exact needs, timeline unknown

## Recommendation
Start with **Option B** (daily summary cron) — fast, validates what metrics matter.
If useful, invest in **Option A** later.

## Questions for Martin
1. Daily summary via Telegram acceptable as MVP?
2. What's most important: cost? failures? tasks completed?
3. Need charts/graphs or text summary enough?
