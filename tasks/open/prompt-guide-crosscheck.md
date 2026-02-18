---
id: prompt-guide-crosscheck
status: open
priority: low
created: 2026-02-17
owner: cookie
project: self-improvement
tags: [documentation, prompts]
estimate: 1h
---
# Cross-check Anthropic Prompt Guide Against Workspace Docs

## Objective
Compare `references/anthropic-prompt-guide.md` against existing workspace MD files to identify:
1. Best practices we're NOT following
2. Patterns we could adopt
3. Contradictions to resolve

## Files to Compare

### Priority 1 (Agent Config)
- `AGENTS.md` - Main agent instructions
- `SOUL.md` - Persona/tone guidelines (if exists)
- `TOOLS.md` - Tool usage patterns

### Priority 2 (Skills)
- `skills/*/SKILL.md` - Individual skill instructions
- Compare XML tag usage, example patterns, structure

### Priority 3 (Projects)
- `memory/projects/*.md` - Project documentation style

## Key Checks

1. **XML Tag Usage**: Are we using `<instructions>`, `<context>`, `<examples>` consistently?
2. **Few-Shot Examples**: Do our skills include enough examples?
3. **Query Classification**: Could we adopt depth-first/breadth-first patterns for tasks?
4. **Sub-agent Guidelines**: Compare our AGENTS.md sub-agent patterns to Anthropic's

## Output
- List of actionable improvements
- PR to update affected files OR create issues for each improvement

## Notes
- This is infrastructure polish, not revenue-generating
- Do during low-priority time or delegate to nightly build
