# Follow-Up Tracker

Auto-detected commitments from conversations. Escalation rules:
- 3 days before due: Add to Morning Report as "upcoming"
- Day of due: Direct Telegram ping
- 1 day after: "Did this happen?" + reschedule offer

## Active Follow-Ups

| What | Context | Due | Status | Source |
|------|---------|-----|--------|--------|
| | | | | |

## Recently Completed
| What | Completed | Notes |
|------|-----------|-------|
| | | |

## Detection Rules
I scan messages for these patterns:
- "follow up with [person]"
- "remind me to [action]"
- "circle back on [topic]"
- "let's revisit [thing]"
- "check in with [person] about [topic]"
- "get back to [person]"
- "reach out to [person]"

Default due date: 7 days from mention unless specified otherwise.
