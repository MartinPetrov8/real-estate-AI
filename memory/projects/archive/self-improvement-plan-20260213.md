# Cookie Self-Improvement Plan
*Based on OpenAI's "Shell + Skills + Compaction" article (Feb 2026)*

## Article Summary
OpenAI released patterns for long-running agents doing real work:
- **Skills**: Reusable versioned instructions (like SOPs)
- **Shell**: Full execution environment for real work
- **Compaction**: Auto-compress context to avoid limits

## Key Insights → My Gaps

### 1. Skill Descriptions as Routing Logic
**Article says:** Write descriptions like routing decisions, not marketing copy. Include "Use when vs. don't use when" blocks.

**My gap:** Need to audit my skill descriptions. Are they clear decision boundaries?

**Action:**
- [ ] Audit all skills in `/home/node/clawd/skills/` and `/app/skills/`
- [ ] Add "Use when / Don't use when" to each SKILL.md
- [ ] Focus on: etsy-*, printable-gen, brave-search (most frequently used)

### 2. Negative Examples Reduce Misfires
**Article says:** Glean saw 20% drop in correct triggering initially, fixed by adding negative examples.

**My gap:** My skills likely lack explicit "don't use for X" cases.

**Action:**
- [ ] Add 2-3 negative examples to each core skill
- [ ] Document edge cases where skills overlap (e.g., brave-search vs xai)

### 3. Templates Inside Skills (Not System Prompt)
**Article says:** Templates in skills = loaded only when needed. Biggest quality + latency gains.

**My gap:** Some of my templates are in AGENTS.md or scattered in memory/. Should be IN the skill.

**Action:**
- [ ] Move output templates into relevant skills
- [ ] Example: Evening check-in template → into a "daily-review" skill
- [ ] Example: Project plan template → into coder skill

### 4. Standard Artifact Handoff Boundary
**Article says:** Use `/mnt/data` as the standard outputs directory. "Tools write to disk, models reason over disk, developers retrieve from disk."

**My gap:** I write files everywhere. No consistent "outputs" location.

**Action:**
- [ ] Create `/host-workspace/outputs/` as my standard artifact directory
- [ ] Generated images, reports, exports → always go there
- [ ] Prevents the Etsy file-loss disaster (sandbox persistence issue)

### 5. Design for Long Runs + Compaction
**Article says:** Plan for continuity. Use compaction as default, not emergency fallback.

**My gap:** Context overflows happen (like earlier today). My daily logs help but aren't optimized for compaction.

**Action:**
- [ ] Structure daily logs for better compaction (clear section headers)
- [ ] Use project files more aggressively (they survive compaction)
- [ ] Pre-compaction flush: always capture critical state to files

### 6. Security: Skills + Networking = High Risk
**Article says:** Assume tool output is untrusted. Keep network allowlists strict.

**My gap:** Skill security scanner exists (`security/scan-skill.sh`) but I don't audit ALL incoming skills.

**Action:**
- [ ] Always run skill scanner before installing ANY external skill
- [ ] Never let skills make arbitrary network calls
- [ ] Document trusted domains in TOOLS.md

## New Skill Ideas (From Article Patterns)

### Pattern A: "Install → Fetch → Write Artifact"
Create skills for:
- [ ] **web-report**: Fetch URL → summarize → write `/outputs/report-{date}.md`
- [ ] **data-clean**: Load CSV → clean → write cleaned version

### Pattern B: "Skills + Shell for Repeatable Workflows"
- [ ] **etsy-workflow**: Research → generate images → create listing → ALL in one skill
- [ ] **morning-brief**: Collect data → format → deliver (currently scattered logic)

### Pattern C: "Skills as Enterprise Workflow Carriers"
- [ ] Turn my project files into "living SOPs" that I execute, not just reference
- [ ] Example: `polymarket.md` → `polymarket-scan` skill with full procedure

## Implementation Priority

### Week 1: Foundation
1. Create `/host-workspace/outputs/` directory structure
2. Audit top 5 most-used skills, add routing logic + negative examples
3. Update AGENTS.md with new artifact conventions

### Week 2: Template Migration
1. Move templates from AGENTS.md into relevant skills
2. Create "daily-review" skill from evening check-in template
3. Create "morning-brief" skill from current cron logic

### Week 3: New Skills
1. Build web-report skill (Pattern A)
2. Consolidate etsy-workflow skill (Pattern B)
3. Convert polymarket.md to executable skill (Pattern C)

## Success Metrics
- [ ] Zero file-loss incidents (artifact handoff boundary working)
- [ ] Reduced context overflows (better compaction-friendly structure)
- [ ] Skill triggers are correct >90% of time (routing logic working)
- [ ] Templates load only when needed (token efficiency)

## Key Quote
> "Skills become living SOPs: updated as your org evolves, and executed consistently by agents."

This is what I want: my project files aren't just notes—they're procedures I execute.

---
*Created: 2026-02-12*
*Status: Planning*
*Next review: 2026-02-19*
