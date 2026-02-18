# Cookie Self-Improvement Plan
*Based on OpenAI's "Shell + Skills + Compaction" article (Feb 2026)*

## Article Summary
OpenAI released patterns for long-running agents doing real work:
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
