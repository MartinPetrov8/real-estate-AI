# Memory Consolidation Proposals

Date: 2026-02-20
Source: tasks/cookie-queue.md

## Scope Executed
Task 2 from cookie-queue.md:
- **Memory Consolidation -> Propose to tasks/consolidation-proposals.md**

## Consolidation Proposals

1. **Weekly Memory Distillation Pass**
   - Merge recurring low-signal daily entries from `memory/YYYY-MM-DD.md` into concise weekly summaries.
   - Keep only durable items in long-term memory:
     - major decisions
     - stable preferences
     - active commitments

2. **Tag Normalization Sweep**
   - Standardize tags to the canonical set: `[decision] [lesson] [todo] [preference]`.
   - Convert freeform variants (`[decide]`, `[next]`, `[note]`) to canonical tags for easier grep-based review.

3. **Project File Drift Check**
   - For each active `memory/projects/*.md`, enforce two always-current sections:
     - `Current State`
     - `Next Steps`
   - Archive stale historical detail to dated subsections to reduce scanning cost.

4. **Duplicate Entry Pruning**
   - Identify repeated summaries across daily files and project files.
   - Keep the more specific version; replace duplicate with a short pointer link.

5. **Open TODO Extraction to Tasks**
   - Parse `[todo]` items from recent daily memory notes.
   - Promote actionable items to `tasks/open/*.md` with priority and owner fields.

6. **Memory Hygiene Trigger Thresholds**
   - Add a lightweight rule:
     - if a daily memory file exceeds ~250 lines, trigger compression pass.
     - if a project memory file exceeds ~400 lines, split by month or milestone.

## Proposed Output Cadence
- **Daily (light):** tag cleanup + todo extraction
- **Weekly (medium):** distillation + duplicate pruning
- **Monthly (deep):** long-term MEMORY.md curation + project-file restructuring

## Success Criteria
- Faster retrieval for past decisions.
- Lower redundancy across daily/project/long-term memory layers.
- Clear handoff from memory notes to actionable task queue.
