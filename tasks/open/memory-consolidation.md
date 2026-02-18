---
id: memory-consolidation
status: open
priority: low
created: 2026-02-16
owner: cookie
tags: [maintenance, memory]
estimate: 30m
recurring: weekly
---
# Weekly Memory Consolidation

## Process
1. Scan `memory/YYYY-MM-DD.md` files (last 7 days)
2. Extract tagged items: [decision], [lesson], [todo], [preference]
3. Propose updates to `MEMORY.md`
4. Clean up redundant entries

## Output
Append proposals to `tasks/consolidation-proposals.md`

## Note
This is a recurring task - recreate weekly.
