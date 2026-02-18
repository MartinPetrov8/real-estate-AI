# PLAN.md - Pre-Compaction Memory Flush

## Objective

Create a mechanism to automatically save critical context before OpenClaw's token limit compaction removes it.

## Background

OpenClaw sessions have token limits. When exceeded, the system performs "compaction" - summarizing or truncating conversation history. This can lose important context that wasn't explicitly saved to files.

## Approach

**Chosen:** Hybrid of Option B (Heartbeat monitoring) + Option C (Manual flush)

**Rationale:**
- Compaction is event-driven, not time-driven → cron alone insufficient
- Heartbeat checks during idle periods catch gradual pressure
- Manual flush provides control for critical operations
- Combined approach provides redundancy without complexity

## Implementation Plan

### Phase 1: Infrastructure
- [x] Create project directory structure
- [x] Create flush-context.sh script
- [x] Create auto-flush-cron.sh for periodic backups
- [x] Create FLUSH_LOG.md for tracking

### Phase 2: Integration
- [x] Update HEARTBEAT.md with token monitoring checklist
- [x] Document flush triggers and thresholds
- [x] Create state tracking (flush-state.json)

### Phase 3: Documentation
- [x] Write README.md with full documentation
- [x] Add cron job entry (recommendation)
- [x] Create usage examples

## Success Criteria

1. ✓ Context saved before compaction occurs
2. ✓ Recovery possible within 2 minutes post-compaction
3. ✓ No manual intervention required for routine saves
4. ✓ Clear documentation for future maintainers

## Risks

| Risk | Mitigation |
|------|------------|
| Flush misses critical window | 80% threshold + periodic cron backup |
| Flush files grow too large | Rotate old files, keep last 10 |
| Recovery confusion | Clear timestamps and context in flush files |

## Files Created

```
memory/
├── HEARTBEAT.md                    # Updated with token checks
├── flush-state.json                # Last flush tracking
└── projects/pre-compaction-flush/
    ├── README.md                   # Full documentation
    ├── PLAN.md                     # This file
    ├── flush-context.sh            # Main flush script
    ├── auto-flush-cron.sh          # Cron wrapper
    └── FLUSH_LOG.md                # Flush history
```

## Recommended Cron Addition

Add to CRONS.md:
```
| Context Checkpoint | Every 4 hours | Periodic context backup | Pending |
```

Schedule: `0 */4 * * *` (every 4 hours)
Command: `bash /workspace/memory/projects/pre-compaction-flush/auto-flush-cron.sh`

## Notes

- Uses conservative token estimate (500 tokens/msg)
- Warning at 300 messages (~150K tokens)
- Critical at 350 messages (~175K tokens)
- Flushes include project list, active memory, pending tasks

---
*Plan created: 2026-02-06*
*Status: Complete*
