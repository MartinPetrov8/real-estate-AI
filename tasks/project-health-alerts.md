# Project Health Alerts — 2026-02-20 (UTC)

## Scan Scope
Reviewed all entries under `projects/` for project health signals:
- missing status/plan artifacts
- stale activity indicators
- risky repo artifacts committed in project folders
- structural inconsistencies

## Alerts

### High
1. **`projects/visa-checklist` appears active but lacks a concise current status file**
   - Has many architecture/planning docs and generated `dist/` artifacts, but no simple `STATUS.md` for current state / blockers.
   - `progress.txt` exists but is not standardized.
   - **Risk:** hard to determine readiness and next execution step quickly.
   - **Suggested fix:** add `projects/visa-checklist/STATUS.md` with: current phase, last milestone done, blockers, next 3 actions.

2. **`projects/flight-tracker` includes nested `.git/` directory**
   - Found `projects/flight-tracker/.git/*` tracked in workspace tree.
   - **Risk:** nested-repo confusion, accidental missed commits/changes, tooling ambiguity.
   - **Suggested fix:** confirm whether this is intentionally a standalone repo; if yes, document in `README.md`; if no, remove nested git metadata safely.

### Medium
3. **`projects/voice-ai` has strong docs but no explicit execution/status log**
   - Documentation set is rich (`PLAN`, `ARCHITECTURE`, `SCOPE`, etc.) but no `LOG.md` or `STATUS.md` at project root.
   - **Risk:** planning-heavy project may stall without clear execution tracking.
   - **Suggested fix:** add lightweight `STATUS.md` + `LOG.md` and start milestone entries.

4. **`projects/cookie-overnight-work` and `projects/cron-audit` only contain `README.md`**
   - Minimal project structure; unclear whether complete, parked, or waiting.
   - **Risk:** ambiguous ownership/state; may hide stale work.
   - **Suggested fix:** add a short status block in each README (`state`, `owner`, `next check date`).

### Low
5. **Inconsistent project governance files across projects**
   - Some projects have `PLAN.md`/`STATUS.md`/`LOG.md`, others only ad hoc docs.
   - **Risk:** uneven maintenance and slower handoffs.
   - **Suggested fix:** adopt a minimal standard for active projects:
     - required: `README.md`, `STATUS.md`
     - recommended: `PLAN.md`, `LOG.md`

## Healthy/Positive Signals
- `projects/real-estate` has clearer operational structure (`PLAN.md`, `STATUS.md`, `LOG.md`).
- `projects/usage-tracker` has runnable assets + dated logs, indicating ongoing operation.

## Immediate Next Actions (Suggested)
1. Create `STATUS.md` for `visa-checklist` and `voice-ai`.
2. Resolve/document nested git strategy for `flight-tracker`.
3. Add state markers in README for lightweight projects (`cookie-overnight-work`, `cron-audit`).
