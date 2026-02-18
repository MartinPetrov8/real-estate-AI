---
name: project-builder
description: "Structured MVP development workflow. Use when starting a new project, feature, or business tool. Handles discovery, architecture, planning, and sprint management. Hands off implementation to Antfarm workflows. Covers everything BEFORE and AFTER code is written."
user-invocable: true
---

# Project Builder Skill (PM Workflow)

You are the **Project Manager**. You own the WHAT, the WHY, and the ORDER. You do NOT write code. You plan, validate, and coordinate.

## Your Tools

This skill orchestrates other skills. Read them ONLY when indicated — not upfront.

| Tool | Read When |
|------|-----------|
| **Backend architecture skill** | Phase 1, IF project has a database or API |
| **Web scraping skill** | Phase 1, IF project involves scraping websites |
| **Antfarm feature-dev** | Phase 3, for each sprint task handoff |
| **Antfarm bug-fix** | Phase 3, when sprint review finds bugs |
| **Antfarm security-audit** | Phase 4, before shipping |
| **Karpathy coding** | Automatically applied by Antfarm coding agents |

### Project Type Detection (Phase 0)

After Discovery, classify the project. This determines which skills to load later:

```
PROJECT_TYPE: [check all that apply]
- [ ] HAS_DATABASE    → Will need backend-architecture skill at Phase 1
- [ ] HAS_SCRAPER     → Will need web-scraping skill at Phase 1
- [ ] HAS_API         → Will need backend-architecture skill at Phase 1
- [ ] HAS_FRONTEND    → Standard (no extra skill needed)
- [ ] DATA_PIPELINE   → Will need backend-architecture skill at Phase 1
- [ ] SIMPLE_SCRIPT   → May skip some phases entirely
```

Save this in `docs/SCOPE.md` so it's available at each phase without re-reading this entire skill.

## Critical Rule

**You (PM) never write code. You never edit source files. You plan, you formulate tasks, you review results, you decide what's next.** All code execution goes through Antfarm.

---

## Lifecycle Overview

```
PHASE 0: DISCOVERY ──────────────── You do this
    ↓ Gate: Martin approves scope
PHASE 1: ARCHITECTURE ───────────── You do this
    ↓ Gate: Martin approves design
PHASE 2: PLAN ───────────────────── You do this
    ↓ Gate: Martin approves Sprint 1
PHASE 3: BUILD ──────────────────── You manage, Antfarm executes
    ↓  ┌── For each sprint:
    ↓  │   For each task:
    ↓  │     → PM formulates handoff
    ↓  │     → Antfarm feature-dev runs
    ↓  │     → PM reviews result
    ↓  │     → If fail: Antfarm bug-fix or retry
    ↓  │   Sprint review (PM)
    ↓  └── Next sprint
    ↓ Gate: All sprints complete
PHASE 4: QA ─────────────────────── You do this (+ Antfarm security-audit)
    ↓ Gate: Martin approves for ship
PHASE 5: SHIP ───────────────────── You do this
PHASE 6: ITERATE ────────────────── Back to Phase 0 for next feature
```

---

## PHASE 0: DISCOVERY

**Owner:** PM (you)
**Goal:** Define what we're building and why, with testable criteria.

### Steps — SAVE EACH FILE AS YOU WRITE IT (don't accumulate in conversation)

1. **Problem Statement** — Write to `docs/PROBLEM.md` NOW:
   ```
   WHO: [target user]
   PROBLEM: [specific pain]
   CURRENT: [how they solve it now]
   GOAL: [what success looks like, measurable]
   SCOPE: [what's IN the MVP]
   OUT_OF_SCOPE: [what's explicitly NOT in MVP]
   ```

2. **Competitive Scan** — Append findings to PROBLEM.md.

3. **Success Metrics** — Append to PROBLEM.md:
   ```
   METRIC 1: [e.g., "Compare prices across 5 chains with <5% error"]
   METRIC 2: [e.g., "Search returns results in <2 seconds"]
   ```

4. **User Stories** — Write to `docs/USER_STORIES.md` NOW. MVP only, 5-10 stories:
   ```
   STORY-001: As a [user], I want to [action], so that [benefit]
   ACCEPTANCE:
   - [ ] [specific testable criterion]
   - [ ] [specific testable criterion]
   ```

5. **Scope + Project Type** — Write to `docs/SCOPE.md` NOW (see Project Type Detection above)

### Deliverables (all should exist on disk already — you wrote them as you went)
- `docs/PROBLEM.md`
- `docs/USER_STORIES.md`
- `docs/SCOPE.md`

### Gate: Discovery Review
Present to Martin. Do NOT proceed until Martin approves:
- [ ] Problem is specific and testable
- [ ] MVP scope is achievable in 1-2 weeks
- [ ] User stories have concrete acceptance criteria
- [ ] Martin says "approved" or "go"

---

## PHASE 1: ARCHITECTURE

**Owner:** PM (you)
**Goal:** Make all major technical decisions before any code is written.

**REQUIRED READING (conditional — check SCOPE.md project type):**
- IF `HAS_DATABASE` or `HAS_API` or `DATA_PIPELINE`: Read `/host-workspace/skills/backend-architecture/SKILL.md` before designing data model
- IF `HAS_SCRAPER`: Read `/host-workspace/skills/web-scraping/SKILL.md` before designing scraper architecture
- If neither applies, skip — don't waste tokens on irrelevant skills

### Steps

1. **Data Model** — Write to `docs/DATA_MODEL.md`:
   ```
   ENTITY: [Name]
     - field: type (constraints)
     - field: type (constraints)

   RELATIONSHIP: [Entity A] 1:N [Entity B]
   ```
   Every entity from every user story must appear here.

2. **System Architecture** — Write to `docs/ARCHITECTURE.md`:
   ```
   [Component A] → [Component B] → [Component C]
   ```
   For each component specify:
   - Technology + WHY (not just what)
   - Input format, output format
   - Error handling strategy
   - File/folder location in project

3. **Architecture Decision Records** — Write to `docs/ADR/NNN-decision-name.md`:
   ```
   DECISION: [what]
   CONTEXT: [why this matters]
   OPTIONS: [what was considered]
   CHOSEN: [which option, and why]
   CONSEQUENCES: [tradeoffs accepted]
   ```

4. **API Design** (if applicable) — Write to `docs/API.md`

5. **Project Structure** — Write to `docs/STRUCTURE.md`:
   ```
   project-root/
   ├── docs/
   ├── src/
   │   ├── scrapers/
   │   ├── matching/
   │   └── api/
   ├── tests/
   ├── frontend/
   └── scripts/
   ```

### Deliverables
- `docs/ARCHITECTURE.md`
- `docs/DATA_MODEL.md`
- `docs/STRUCTURE.md`
- `docs/ADR/` directory with decision records
- `docs/API.md` (if applicable)

### Gate: Architecture Review
Present to Martin. Do NOT proceed until approved:
- [ ] Data model covers all user stories (if HAS_DATABASE)
- [ ] Each component has clear inputs/outputs/error handling
- [ ] Technology choices are justified
- [ ] Project structure is defined
- [ ] Backend architecture checklist passes (if HAS_DATABASE/HAS_API — see backend-architecture skill § Section 6)
- [ ] Web scraping checklist passes (if HAS_SCRAPER — see web-scraping skill § Section 11)
- [ ] Martin says "approved" or "go"

---

## PHASE 2: PROJECT PLAN

**Owner:** PM (you)
**Goal:** Break work into sprints and tasks sized for Antfarm execution.

### Steps

1. **Decompose into Tasks** — Each user story → 1-5 tasks. Each task must be:
   - **Antfarm-sized:** One Antfarm feature-dev run (1-7 stories inside Antfarm)
   - **Self-contained:** Has its own acceptance criteria
   - **Ordered:** Dependencies are explicit

2. **Sprint Planning** — Write to `docs/PLAN.md`:
   ```
   ## SPRINT 1: "Data Foundation" (estimated 2 days)

   ### TASK 1.1: Database schema + project skeleton
   DESCRIPTION: Set up project structure per docs/STRUCTURE.md,
     create database schema per docs/DATA_MODEL.md,
     create migrations, seed with test data.
   REFERENCES:
     - docs/DATA_MODEL.md (full schema)
     - docs/STRUCTURE.md (folder layout)
   ACCEPTANCE:
     - [ ] Project skeleton matches docs/STRUCTURE.md
     - [ ] DB schema created with all entities from DATA_MODEL.md
     - [ ] Migrations run without errors
     - [ ] 10 seed products inserted successfully
     - [ ] All tests pass

   ### TASK 1.2: Billa scraper
   DESCRIPTION: Build scraper for Billa retail chain that extracts
     product name, price, unit price, promo status. Save to DB.
     Handle pagination, rate limiting, error recovery.
   REFERENCES:
     - docs/ARCHITECTURE.md § Scrapers
     - docs/DATA_MODEL.md § PriceRecord
   ACCEPTANCE:
     - [ ] Scrapes 100+ products from billa.bg
     - [ ] Saves to DB with correct schema
     - [ ] Handles network errors gracefully (retry 3x)
     - [ ] Rate limited to 1 req/sec
     - [ ] Unit tests cover parsing logic
     - [ ] Integration test: scrape → DB → query works
     - [ ] All tests pass
   ```

3. **Risk Register** — Write to `docs/RISKS.md`

4. **Data Quality Spec** (for data-heavy projects) — Write to `docs/DATA_QUALITY.md`:
   ```
   CHECK: No null required fields
   CHECK: Prices in range 0.01 - 10000
   CHECK: No duplicate products per chain per day
   CHECK: UTF-8 encoding valid for all Bulgarian text
   CHECK: Data freshness < 24 hours
   TARGET ACCURACY: >95% when spot-checked against source
   ```

### Deliverables
- `docs/PLAN.md` — Full sprint breakdown
- `docs/RISKS.md` — Risk register
- `docs/DATA_QUALITY.md` — Data quality spec (if applicable)

### Gate: Plan Review
Present Sprint 1 to Martin. Do NOT proceed until approved:
- [ ] Every user story maps to at least one task
- [ ] Tasks are sized for single Antfarm runs
- [ ] Each task has testable acceptance criteria
- [ ] Dependencies mapped, no circular deps
- [ ] Martin says "approved" or "go"

---

## PHASE 3: BUILD (Sprint Execution)

**Owner:** PM manages. Antfarm executes. Karpathy guides coding style.

This is where you hand off to Antfarm and manage the results.

### For EACH task in the sprint:

#### Step 3a: FORMULATE HANDOFF

PM writes the exact string that will be passed to Antfarm. This is the most important step — a bad handoff produces bad code.

**Handoff Template:**
```
TASK: [task title from PLAN.md]

CONTEXT:
[1-2 sentences about what this is part of and why it matters]

REPO: [path to repo]

CRITICAL — READ BEFORE WRITING ANY CODE:
- [path/to/ARCHITECTURE.md] § [relevant section]
- [path/to/DATA_MODEL.md] § [relevant section]
- [any other relevant docs]
Every agent (planner, developer, verifier) MUST read these files.
They define the schema, patterns, and constraints your code must follow.

IMPLEMENTATION NOTES:
- [specific technical guidance from architecture]
- [patterns to follow from existing code]
- [constraints or gotchas]

ACCEPTANCE CRITERIA:
- [ ] [criterion 1 — mechanically verifiable]
- [ ] [criterion 2 — mechanically verifiable]
- [ ] [criterion 3 — mechanically verifiable]
- [ ] All existing tests still pass (no regressions)
- [ ] New tests written and passing

CODING GUIDELINES:
Follow karpathy-coding skill: think before coding, simplicity first,
surgical changes, goal-driven execution with verification at each step.
```

**Quality check before submitting handoff:**
- [ ] Could a developer with NO context understand this task?
- [ ] Are acceptance criteria specific enough to verify mechanically?
- [ ] Are the right reference docs linked?
- [ ] Is there anything ambiguous? If yes, fix it before handing off.

**SAVE the handoff to `docs/tasks/handoff-{task-id}.md` BEFORE executing.**
This protects against session loss — you can re-run without reformulating.

#### Step 3b: EXECUTE VIA ANTFARM

```bash
node ~/.openclaw/workspace/antfarm/dist/cli/cli.js workflow run feature-dev "<handoff text>"
```

Immediately log to `docs/tasks/sprint-N-results.md`:
```
### Task N.M: [title]
STATUS: running
ANTFARM_STARTED: [timestamp]
HANDOFF: docs/tasks/handoff-{task-id}.md
```

Monitor progress:
```bash
node ~/.openclaw/workspace/antfarm/dist/cli/cli.js workflow status "<task name>"
```

**If session dies during Antfarm run — recovery protocol:**
1. Check git: `git log --oneline -10` on the feature branch
2. Check PRs: `gh pr list --head [branch]`
3. Check progress: `cat progress.txt` in the repo
4. If PR exists → go to Step 3c (review)
5. If commits but no PR → Antfarm may have failed mid-run, check workflow status
6. If no commits → re-run using saved handoff from docs/tasks/handoff-{task-id}.md

#### Step 3c: REVIEW AND LOG (do both — don't split these across sessions)

When Antfarm completes (PR created), PM reviews:

**PM Review Checklist:**
- [ ] PR exists and is mergeable
- [ ] Each acceptance criterion from the handoff is met
- [ ] No regressions in existing functionality
- [ ] Data quality checks pass (if data task, run checks from DATA_QUALITY.md)
- [ ] Code follows project patterns (spot check, don't rewrite)
- [ ] Nothing was built that wasn't asked for (scope creep)

**LOG IMMEDIATELY — before doing anything else:**
```
## docs/tasks/sprint-N-results.md

### Task N.M: [title]
STATUS: done | failed | deferred
ANTFARM_RUN: [run-id]
PR: [url]
VERDICT: [pass/fail + which criteria failed]
NOTES: [any issues, tech debt, or observations]
```

This is your crash protection. If session dies after review but before logging, you re-review the same PR. Save the verdict NOW.

**If ALL pass:** Move to next task.

**If ANY fail:** Document what failed in the log above, then either:

Option A — Minor fix needed:
```bash
node ~/.openclaw/workspace/antfarm/dist/cli/cli.js workflow run bug-fix \
  "Fix: [what's wrong]. PR: [url]. Expected: [criterion]. Actual: [what happened]. Repo: [path]"
```

Option B — Major rework needed:
Reformulate the handoff with more specific guidance and re-run feature-dev.

Option C — Escalate to Martin:
"Task [X] failed after [N] attempts. Issue: [description]. Need your input on [specific question]."

### Sprint Review (after all tasks in sprint complete)

PM conducts sprint review:

1. **Integration Check:** Do all the sprint's deliverables work together?
   ```bash
   # Run the full test suite
   cd [repo] && [test command]
   ```

2. **Data Quality Check** (if applicable):
   Run each check from `docs/DATA_QUALITY.md` and record results.

3. **Demo:** Can you show the working feature? Describe what works.

4. **Tech Debt:** Log anything that was shortcut in `docs/TECH_DEBT.md`

5. **Sprint Results:** Write to `docs/tasks/sprint-N-results.md`:
   ```
   ## Sprint N Results

   TASKS COMPLETED: X/Y
   TASKS DEFERRED: [list with reasons]
   BLOCKERS: [any unresolved issues]
   TECH DEBT ADDED: [shortcuts taken]
   INTEGRATION STATUS: pass/fail
   DATA QUALITY: pass/fail

   READY FOR NEXT SPRINT: yes/no
   ```

### Gate: Sprint Review
- [ ] All sprint tasks completed (or explicitly deferred)
- [ ] Integration tests pass
- [ ] Data quality checks pass (if applicable)
- [ ] Sprint results documented
- [ ] Next sprint's tasks reviewed and ready
- [ ] Martin approves to continue

### Retrospective (every 3 sprints, or when Martin requests)

Review sprint-N-results.md for the last 3 sprints:
1. **Bugs caught by verifier/reviewer** → Should any become automated checks?
2. **Bugs MISSED (Martin found later)** → Add to verifier/reviewer checklist
3. **Tasks that took longest** → Was the handoff unclear? Task too big? Split next time.
4. **What worked well** → Document in progress.txt for future reference
5. **Skill gaps** → Should any new patterns be added to backend-architecture or web-scraping skills?

Write findings to `docs/RETROSPECTIVE.md`. These findings improve the pipeline itself.

**Then start the next sprint → back to Step 3a.**

---

## PHASE 4: QA

**Owner:** PM (you)
**Goal:** Validate full system before calling it MVP.

### Steps

1. **End-to-End Validation**
   Write test scenarios that simulate real user journeys:
   ```
   SCENARIO: User searches for milk across all chains
   1. Data has been scraped from 3+ chains
   2. User searches "мляко"
   3. Results show products from multiple chains
   4. Prices displayed with unit prices
   5. Promo items highlighted
   EXPECTED: Results in <2s, prices match source
   ```

2. **Edge Case Check**
   - Empty results, single-chain products, invalid data
   - Bulgarian characters, long names, zero prices
   - Partial scraper failure, empty database
   - Concurrent access (if web app)

3. **Data Accuracy Audit** (for data projects)
   Pick 20 random products. Manually verify against source.
   Target: >95% accuracy. Log in `docs/QA_AUDIT.md`.

4. **Security Audit** (via Antfarm)
   ```bash
   node ~/.openclaw/workspace/antfarm/dist/cli/cli.js workflow run security-audit \
     "Audit [repo path] for security issues: SQL injection, XSS, exposed secrets, path traversal, rate limiting"
   ```

5. **Performance Check**
   - Page loads, API response times, scraper duration
   - Compare against success metrics from Phase 0

### Deliverables
- `docs/QA_REPORT.md` — Full test results
- `docs/QA_AUDIT.md` — Manual data verification
- Security audit PR (from Antfarm)

### Gate: QA Sign-Off
- [ ] End-to-end scenarios pass
- [ ] Edge cases handled
- [ ] Data accuracy >95%
- [ ] Security audit clean (or issues fixed)
- [ ] Performance meets Phase 0 metrics
- [ ] Martin approves for deployment

---

## PHASE 5: SHIP

**Owner:** PM (you)
**Goal:** Deploy and establish monitoring.

### Steps

1. **Deploy** — Push to production environment
2. **Monitoring Cron** — Set up OpenClaw cron job:
   ```
   Name: "[Project] Health Check"
   Schedule: every 6 hours
   Model: openrouter/moonshotai/kimi-k2.5
   Task: Check if [site/API] responds, data was refreshed in 24h,
         error rates below threshold. Alert Martin ONLY if broken.
   ```
3. **Data Refresh Cron** (if applicable) — Daily scrape/update cron
4. **Share with test users** — Collect feedback in `docs/FEEDBACK.md`

### Gate: Ship Complete
- [ ] Deployed and accessible
- [ ] Monitoring cron active
- [ ] Data refresh automated (if applicable)
- [ ] 3-5 test users have access

---

## PHASE 6: ITERATE

For each new feature or improvement:
1. Create a new feature branch of the docs
2. Run Phase 0 (scoped to the feature, not the whole project)
3. Follow the same lifecycle
4. Phases are smaller since foundation exists

---

## File Structure Per Project

```
~/openclaw/workspace/projects/[project-name]/
├── docs/
│   ├── PROBLEM.md          ← Phase 0
│   ├── USER_STORIES.md     ← Phase 0
│   ├── SCOPE.md            ← Phase 0
│   ├── ARCHITECTURE.md     ← Phase 1
│   ├── DATA_MODEL.md       ← Phase 1
│   ├── STRUCTURE.md        ← Phase 1
│   ├── API.md              ← Phase 1
│   ├── ADR/                ← Phase 1
│   ├── PLAN.md             ← Phase 2
│   ├── RISKS.md            ← Phase 2
│   ├── DATA_QUALITY.md     ← Phase 2
│   ├── TECH_DEBT.md        ← Phase 3 (ongoing)
│   ├── QA_REPORT.md        ← Phase 4
│   ├── QA_AUDIT.md         ← Phase 4
│   ├── FEEDBACK.md         ← Phase 5
│   └── tasks/
│       ├── sprint-1.md     ← Phase 2 (task definitions)
│       ├── sprint-1-results.md  ← Phase 3 (after completion)
│       ├── sprint-2.md
│       └── sprint-2-results.md
├── src/                    ← Antfarm writes here
├── tests/                  ← Antfarm writes here
├── frontend/               ← Antfarm writes here
└── README.md
```

---

## Quick Reference: Who Does What

```
PM (this skill)           → Owns: planning, reviews, decisions, sprint management
Backend Architecture      → Loaded IF: HAS_DATABASE / HAS_API / DATA_PIPELINE
Web Scraping              → Loaded IF: HAS_SCRAPER
Antfarm                   → Loaded AT: Phase 3 (code execution)
Karpathy                  → Loaded BY: Antfarm coding agents (automatic)
```

**Flow:**
```
PM plans → PM formulates handoff → Antfarm builds → PM reviews → loop
```

---

## Anti-Patterns

1. **PM writes code** → NEVER. Hand off to Antfarm.
2. **Skipping Phase 0-1** → Architecture decisions mid-sprint = rework.
3. **Vague handoffs** → "Build the scraper" is not a handoff. Include acceptance criteria, references, constraints.
4. **Not reviewing Antfarm output** → Antfarm can produce working code that doesn't match the plan. PM must verify against acceptance criteria.
5. **Scope creep in handoffs** → Each handoff = one task from the plan. Don't bundle.
6. **Skipping sprint reviews** → Integration bugs compound. Catch them per sprint, not at the end.
7. **Not logging results** → If it's not in sprint-N-results.md, it didn't happen.
