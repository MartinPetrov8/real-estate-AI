# Context Flush Log

*Record of all pre-compaction memory flushes.*

| Timestamp | Reason | Context Saved | Notes |
|-----------|--------|---------------|-------|
| 2026-02-06 15:10:00 UTC | init | N/A | Log initialized |
| 2026-02-06 15:15:00 UTC | test | test-flush.md | Test entry |

---

## Summary Statistics

- **Total flushes:** 2
- **Last flush:** 2026-02-06 15:15:00 UTC
- **Auto-flushes:** 0
- **Manual flushes:** 1
- **Emergency flushes:** 0

## Flush Types

- **manual** - User explicitly requested context save
- **auto** - Triggered by heartbeat token threshold check
- **cron** - Scheduled periodic save
- **emergency** - Critical token pressure, immediate flush required

---

## Recovery Notes

If compaction occurs and context is lost:

1. Check this log for most recent flush
2. Read the referenced context file
3. Summarize lost context from the saved file
4. Continue work from last known state
