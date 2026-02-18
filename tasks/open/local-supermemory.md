---
id: local-supermemory
status: open
priority: low
created: 2026-02-17
owner: cookie
project: self-improvement
tags: [memory, infrastructure]
estimate: 8h
---
# Build Local Supermemory Alternative

Implement Supermemory-inspired memory improvements locally (no cloud dependency).

## Inspiration
- Supermemory OpenClaw plugin by @DhravyaShah
- Blog post: vector-graph hybrid, hooks, temporal decay, auto-recall
- Their benchmark: 85.9% vs 58.3% (RAG) vs 54.2% (filesystem)

## Phases

### Phase 1: Auto-Recall (30min)
- Update AGENTS.md: mandatory `memory_search` before every significant response
- Mimics hook-based auto-recall without JS hooks

### Phase 2: Local Vector Store (4-6h)
- ChromaDB or SQLite-vec for semantic search
- Replace flat-file grep with vector queries
- Ollama for local embeddings (free)

### Phase 3: Auto-Capture Pipeline (2-3h)
- Post-session sub-agent extracts facts/decisions/todos
- Dedup against existing vectors before saving
- Merge instead of append

### Phase 4: Temporal Decay (future)
- Fade old memories based on access time + relevance
- Periodic cleanup cron

## Key Constraint
- 100% local — no external memory APIs
- Use Ollama for embeddings + extraction
- Privacy: all data stays on host
