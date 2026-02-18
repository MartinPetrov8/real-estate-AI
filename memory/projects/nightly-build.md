# Nightly Build Routine

**Status:** 🟢 Active  
**Approved:** 2026-02-07  
**Est. Time:** 2h setup + 30min/night

---

## Goal
Automated nightly routine that improves systems while Martin sleeps. Wake up to better workspace.

## Concept
- Runs at 01:00 UTC (03:00 Sofia)
- Picks ONE task from backlog
- Implements silently
- Logs what was done
- No messages unless approval needed

## Deliverables
1. [x] Cron job (already exists: `02d15cd5-7e48-4e8d-9923-414a37d349ed`)
2. [ ] Backlog file with prioritized tasks
3. [ ] Execution rules (what's allowed, what needs approval)
4. [ ] Log file for tracking progress

## Current Cron Status
- **Name:** Nightly Build
- **Schedule:** 01:00 UTC daily
- **Model:** Kimi (cost-efficient)
- **Last run:** 2026-02-06 01:00 UTC

## Backlog Location
`/host-workspace/memory/nightly-build-ideas.md`

## Rules (from existing cron)
1. No APIs that cost money
2. No spending
3. No config changes
4. No external messages unless approval needed
5. Mark task [x] when done
6. Log to nightly-build-log.md

## Task Categories

### Safe to Auto-Execute
- [ ] Organize memory files
- [ ] Update documentation
- [ ] Clean up old/stale files
- [ ] Consolidate duplicate code
- [ ] Add comments to scripts
- [ ] Create helper utilities

### Needs Approval First
- [ ] New API integrations
- [ ] New cron jobs
- [ ] External service setup
- [ ] Anything with cost

## Progress Log
See: `/host-workspace/memory/nightly-build-log.md`

---

*Created: 2026-02-07*
