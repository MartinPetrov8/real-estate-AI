# Cron Audit Project

**Started:** 2026-02-14  
**Status:** In Progress  
**Owner:** Cookie 🍪

---

## Executive Summary

**Total Jobs:** 31  
**Enabled:** 18  
**Disabled:** 13  

### Critical Issues Found

| Issue | Severity | Jobs Affected |
|-------|----------|---------------|
| Duplicate nightly builds | HIGH | 2 jobs running same time |
| Duplicate BCPEA scrapers | HIGH | 2 jobs scraping same source |
| Expired one-shot jobs | MEDIUM | 5 jobs (never cleaned up) |
| Memory job overlap | MEDIUM | 2 jobs doing similar work |
| Excessive Polymarket jobs | LOW | 3 jobs (may be intentional) |

---

## Full Job Inventory

### ✅ ENABLED JOBS (18)

#### Polymarket (3 jobs)
| Name | Schedule | Model | Purpose | Value |
|------|----------|-------|---------|-------|
| Polymarket Hourly Data | `:05 * * * *` | Kimi | Fast scan, no Grok | ✅ Core |
| Polymarket Full Scan + Kimi | `:10 */2 * * *` | Kimi | Full scan + consensus | ✅ Core |
| Position Monitor | `0 9,15,21 * * *` | Kimi | News check on positions | ✅ Core |

**Assessment:** All 3 serve distinct purposes. Keep as-is.

---

#### Real Estate (4 jobs) ⚠️ REDUNDANCY
| Name | Schedule | Model | Purpose | Value |
|------|----------|-------|---------|-------|
| Real Estate Market Scraper | `06:00 Sofia` | Kimi | Scrape market listings | ✅ Keep |
| Daily alo.bg Property Scan | `08:00 Sofia` | Kimi | Scrape alo.bg | ✅ Keep |
| КЧСИ Daily Scrape + Market Match | `09:00 Sofia` | Kimi | BCPEA auctions | ✅ Keep |
| **BCPEA Daily Auction Scrape** | `07:00 UTC` | Kimi | BCPEA auctions | ⚠️ **DUPLICATE** |

**Issue:** КЧСИ job (09:00 Sofia) and BCPEA job (07:00 UTC = 09:00 Sofia) both scrape BCPEA!  
**Action:** Disable BCPEA Daily Auction Scrape — КЧСИ job is more comprehensive.

---

#### Memory & Maintenance (6 jobs) ⚠️ OVERLAP
| Name | Schedule | Model | Purpose | Value |
|------|----------|-------|---------|-------|
| End-of-Day Memory Reflection | `20:00 UTC` | Kimi | Create daily file | ✅ Keep |
| memory-sync | `23:30 Sofia` | Kimi | Index to vector DB | ✅ Keep |
| Daily Memory Consolidation | `21:30 UTC` | Kimi | Extract tags, propose MEMORY.md | ⚠️ **OVERLAPS** |
| nightly-build (Sofia) | `01:00 Sofia` | Kimi | Fix friction points | ⚠️ **DUPLICATE** |
| Nightly Build (UTC) | `01:00 UTC` | Kimi | Pick from backlog | ⚠️ **DUPLICATE** |
| Weekly Memory Consolidation | `08:00 UTC Sunday` | Kimi | Weekly rollup | ✅ Keep |

**Issues:**
1. **Duplicate Nightly Builds** — Two jobs at different times both called "nightly build"
2. **Memory Consolidation Overlap** — Daily Memory Consolidation (21:30 UTC) does similar work to Weekly

**Actions:**
- Merge nightly builds into ONE (01:00 Sofia = 23:00 UTC)
- Keep Daily Memory Consolidation — it proposes changes, Weekly actually writes

---

#### Cookie Overnight System (3 jobs)
| Name | Schedule | Model | Purpose | Value |
|------|----------|-------|---------|-------|
| Evening Check-in | `16:30 UTC` | main | Prompt Martin | ✅ Keep |
| Cookie Overnight Work Queue | `23:00 UTC` | Kimi | Spawn sub-agents | ✅ Keep |
| Morning Report v2 | `06:30 UTC` | Kimi | Compile results | ✅ Keep |

**Assessment:** Well-designed system. Keep as-is.

---

#### Other (2 jobs)
| Name | Schedule | Model | Purpose | Value |
|------|----------|-------|---------|-------|
| Flight Price Check SOF-BUD | `06:00 UTC` | Kimi | Flight monitoring | ✅ Keep (until Jun 2026) |
| Moltbook Weekly Digest | `07:00 Sofia Sunday` | Kimi | Community digest | ✅ Keep |
| Monthly Review | `08:00 UTC 1st` | main | Monthly review prompt | ✅ Keep |

---

### ⏸️ DISABLED JOBS (13)

#### Expired One-Shots (5) — DELETE
| Name | Was Scheduled For | Status |
|------|-------------------|--------|
| Real Estate Morning Report | Feb 2, 2026 | Ran, never cleaned |
| Business Ideas Report | Feb 3, 2025 | Ran, never cleaned |
| Business Research Delivery | Feb 6, 2026 | Ran, never cleaned |
| Morning Debrief + Ideas | Feb 7, 2025 | Ran, never cleaned |

**Action:** Remove all — they're clutter.

---

#### Replaced/Superseded (4) — DELETE
| Name | Replaced By |
|------|-------------|
| Polymarket v2.0 Hourly Scan | Polymarket Hourly Data |
| Polymarket Scanner | Polymarket Full Scan + Kimi |
| Polymarket Scanner Review | Position Monitor |
| Morning Brief for Martin | Morning Report v2 |

**Action:** Remove all — superseded by better versions.

---

#### Intentionally Disabled (4) — KEEP DISABLED
| Name | Last Run | Reason Disabled |
|------|----------|-----------------|
| Cloudflare Agents - WhatsApp | Feb 3 | Monitoring paused |
| Cloudflare Agents - Wizard/UI | Feb 3 | Monitoring paused |
| qmd-skill WSL/Windows | Feb 3 | Monitoring paused |
| Moltbook Daily Content Check | Feb 3 | Replaced by weekly |
| Polymarket Weekend Scanner | Feb 8 | Merged into main scanner |

**Action:** Keep for now — can re-enable if needed.

---

## Proposed Actions

### Immediate (Remove Duplicates)
1. ❌ **Disable:** `BCPEA Daily Auction Scrape` (duplicate of КЧСИ job)
2. ❌ **Disable:** `nightly-build` (Sofia) OR `Nightly Build` (UTC) — merge into one
3. 🗑️ **Delete:** 5 expired one-shot jobs
4. 🗑️ **Delete:** 4 superseded disabled jobs

### Consolidation Plan

#### Before (18 enabled)
```
Polymarket: 3 jobs
Real Estate: 4 jobs
Memory: 6 jobs
Cookie System: 3 jobs
Other: 2 jobs
```

#### After (15 enabled)
```
Polymarket: 3 jobs (unchanged)
Real Estate: 3 jobs (-1 duplicate)
Memory: 4 jobs (-2 merged)
Cookie System: 3 jobs (unchanged)
Other: 2 jobs (unchanged)
```

#### Deleted (9 total)
- 5 expired one-shots
- 4 superseded jobs

---

## Value Assessment

### High Value (Keep & Monitor)
- Polymarket scanner system (makes money)
- Real Estate scrapers (finds deals)
- Cookie overnight system (productivity)

### Medium Value (Keep, Review Monthly)
- Memory consolidation jobs
- Flight monitor (time-limited)
- Moltbook weekly

### Low Value (Consider Removing)
- None currently — disabled jobs are already off

---

## Completed Actions (2026-02-14)

### Disabled (2)
- [x] `nightly-build` (Sofia) — kept UTC version instead
- [x] `BCPEA Daily Auction Scrape` — kept КЧСИ version instead

### Deleted (8)
**Expired one-shots:**
- [x] Real Estate Morning Report
- [x] Business Ideas Report
- [x] Business Research Delivery
- [x] Morning Debrief + Ideas

**Superseded jobs:**
- [x] Polymarket v2.0 Hourly Scan
- [x] Polymarket Scanner
- [x] Polymarket Scanner Review
- [x] Morning Brief for Martin

---

## Final State

**Before:** 31 jobs (18 enabled)  
**After:** 23 jobs (15 enabled)  

**Removed:** 8 jobs  
**Disabled:** 2 duplicates  

---

## Added (2026-02-14)

### Memory Archive (100+ lines)
- **Cron ID:** `1593aca4-1939-4794-8ed2-4b0eae93fc8d`
- **Schedule:** 23:30 Sofia daily
- **Script:** `/host-workspace/scripts/archive-bloated-memory.sh`
- **Action:** Trims project files >100 lines, archives full version
- **Log:** `/host-workspace/memory/archive-log.md`

---

## Changes (2026-02-16)

### Deleted (redundant/broken)
- `memory-sync` — used non-existent `memory_write` tool
- `Daily Memory Consolidation` — redundant with Weekly

### Enhanced
- `Weekly Memory Consolidation` — now also archives daily files >14 days old

### Final Memory Pipeline
```
End-of-Day Reflection (20:00 UTC) → Create daily file
    ↓
Memory Archive (23:30 Sofia) → Trim project files >100 lines
    ↓
Weekly Consolidation (Sun 08:00 UTC) → Extract tags, write to MEMORY.md, archive old dailies
```

**Jobs:** 4 → 2 memory jobs (simpler, no broken pieces)

---

*Last updated: 2026-02-16*
