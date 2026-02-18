# Agent PM Skill

## Status: In Progress
## Started: 2025-07-19
## Owner: Cookie + Martin

## What
Build a PM skill that orchestrates agents to deliver e2e working products. Combines PRINCE2 Agile principles with agentic workflow patterns.

## Key Design Decisions
- PM agent back-prompts human with first-principles "why" questions before any work starts
- Quality gates between every stage (not just "does it run" but "does it match spec")
- Recovery loops with root cause analysis (which agent, which input, which decision)
- Tolerance boundaries from PRINCE2 — defined drift limits before escalation
- Exception management path when tolerances breached

## Proposed Phases
0. DISCOVERY — interrogate requirements, 5 whys, output: problem statement + acceptance criteria
1. DECOMPOSITION — bounded deliverables with specs and tolerances
2. EXECUTION — agents work against specs, not vague instructions
3. QUALITY GATE — validator checks against acceptance criteria, root cause on failure
4. INTEGRATION & VERIFICATION — e2e test, regression check, human sign-off

## Research Sources (vetted, high signal)
1. **Anthropic — "Building Effective Agents"** — 6 production patterns, workflows vs agents — anthropic.com/engineering/building-effective-agents
2. **Cognition/Devin — "Don't Build Multi-Agents"** — contrarian take on fragile multi-agent architectures — cognition.ai/blog/dont-build-multi-agents
3. **Andrew Ng — Agentic AI course** — 4 patterns: Reflection, Tool Use, Planning, Multi-Agent — deeplearning.ai/courses/agentic-ai
4. **Google ADK — 8 Multi-Agent Design Patterns** — Generator-Critic maps to quality gates — developers.googleblog.com

## Pending
- [ ] Martin sending PRINCE2 Agile Foundation book (~150 pages) for Cookie to process
- [ ] Draft the PM skill file (SKILL.md + scripts)
- [ ] Evaluate antfarm against new framework — identify gaps
- [ ] Extract PRINCE2 concepts that map to agent orchestration

## Next Steps
- Draft PM skill skeleton (Cookie to do)
- Wait for PRINCE2 book
- Martin reading the 4 research sources himself
