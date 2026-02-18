# TOOLS.md - Local Notes

## Local Dev Servers
- **Test port:** 3001 (Martin can access this) — ALWAYS use 3001
- **Fallback port:** 45943 — if 3001 is blocked by sandbox proxy
- **ONLY these two ports** — Martin has to update yaml for each new port
- Never use other ports (3002, 8080, etc.) — Martin won't see them
- If 3001 is stuck, kill processes before restarting

Skills define *how* tools work. This file is for *your* specifics — the stuff that's unique to your setup.

---

## Model Selection (Best Practices)

### Quick Reference
| Task | Model | Why |
|------|-------|-----|
| **Web research** | Kimi K2.5 | Built-in web search, no Brave quota needed |
| **Image/screenshot analysis** | Kimi K2.5 | Multimodal support |
| **Deep code review** | MiniMax M2.5 | SWE-bench SOTA (80.2%) |
| **Complex agentic tasks** | MiniMax M2.5 | Better tool orchestration |
| **Budget batch jobs** | MiniMax M2.5 | 50% cheaper than Kimi |
| **Simple summarization** | Ollama (local) | Free, fast, no API cost |
| **Complex reasoning** | Opus | When accuracy > cost |

### Model Aliases (use in crons/spawns)
- `nvidia/moonshotai/kimi-k2.5` — Kimi via NVIDIA (FREE, primary for crons)
- `openrouter/moonshotai/kimi-k2.5` — Kimi via OpenRouter (fallback)
- `openrouter/minimax/minimax-m2.5` — MiniMax via OpenRouter

### Cost Comparison (per 1M tokens)
| Model | Input | Output | Total (1M in + 1M out) |
|-------|-------|--------|------------------------|
| **MiniMax M2.5** | $0.30 | $1.20 | **$1.50** |
| **Kimi K2.5** | $0.45 | $2.25 | **$2.70** |
| **Claude Opus** | $15.00 | $75.00 | $90.00 |

**Rule:** Use Kimi/MiniMax for research, Ollama for simple tasks, Opus only when needed.

---

## Local LLM (Ollama)

- **Endpoint:** `http://172.17.0.1:11434`
- **Model:** `llama3.1:8b-instruct-q4_K_M`
- **Use for:** Summarization, simple tasks, anything that doesn't need Opus-level reasoning

### Delegation Rules — USE OLLAMA FOR:
| Task | Use Ollama? |
|------|-------------|
| Summarizing text/articles | ✅ Yes |
| Reformatting/restructuring text | ✅ Yes |
| Simple Q&A (no context needed) | ✅ Yes |
| Translating text | ✅ Yes |
| Generating boilerplate | ✅ Yes |
| Extracting data from text | ✅ Yes |
| Grammar/spelling fixes | ✅ Yes |

### KEEP ON OPUS:
| Task | Why Opus? |
|------|-----------|
| Needs my memory/context | Ollama doesn't have it |
| Web browsing/search | Ollama can't do this |
| Complex reasoning/planning | Opus is smarter |
| Conversations with Martin | Need full context |
| Tool use (cron, browser, etc.) | Ollama can't call tools |

### Example Call
```bash
curl -s http://172.17.0.1:11434/api/generate -d '{
  "model": "llama3.1:8b-instruct-q4_K_M",
  "prompt": "Summarize this in 3 bullet points: [TEXT]",
  "stream": false
}' | jq -r '.response'
```

### When In Doubt
Ask: "Does this need my memory, tools, or complex reasoning?"
- **No** → Ollama
- **Yes** → Opus

---

## Ollama for Memory Work

### 1. Summarize Daily Files (for consolidation)
```bash
curl -s http://172.17.0.1:11434/api/generate -d '{
  "model": "llama3.1:8b-instruct-q4_K_M",
  "prompt": "Extract the key decisions, lessons, todos, and preferences from this daily log. Format as bullet points with tags [decision], [lesson], [todo], [preference]:\n\n[DAILY FILE CONTENT]",
  "stream": false
}' | jq -r '.response'
```

### 2. Check File Redundancy (hygiene)
```bash
curl -s http://172.17.0.1:11434/api/generate -d '{
  "model": "llama3.1:8b-instruct-q4_K_M",
  "prompt": "Compare these two memory entries. Are they redundant? If yes, which should be kept? If no, explain what each uniquely covers:\n\nENTRY 1:\n[TEXT1]\n\nENTRY 2:\n[TEXT2]",
  "stream": false
}' | jq -r '.response'
```

### 3. Compress Verbose Notes
```bash
curl -s http://172.17.0.1:11434/api/generate -d '{
  "model": "llama3.1:8b-instruct-q4_K_M",
  "prompt": "Compress this text to its essential points. Keep all facts, remove fluff:\n\n[VERBOSE TEXT]",
  "stream": false
}' | jq -r '.response'
```

### Memory Work Flow
1. Read daily files with `Read` tool
2. Send content to Ollama for summarization
3. Review Ollama's output (I verify, don't blindly trust)
4. Write refined content to MEMORY.md or project files

---

---

## API Troubleshooting

When external APIs fail:
1. **Check GitHub issues** for the provider (outages, breaking changes)
2. **Error 1010/403** = Cloudflare blocking datacenter IP
3. **Alternative:** Use Kimi (`moonshot/kimi-k2.5`) for web-related analysis — has built-in web search, no Cloudflare issues

### Known Blocks (from sandbox)
- xAI API (api.x.ai) — Cloudflare 1010
- x.ai docs — Cloudflare 403

---

---

## Skill Reference

Quick reference for skills I use regularly. For full docs, see `/app/skills/<name>/SKILL.md`.

### brave-search
**Purpose:** Web search via Brave Search API  
**Location:** `/home/node/clawd/skills/brave-search/`

**When to use:**
- Research topics, news, current events
- Finding documentation or tutorials
- Competitive analysis
- Fact-checking

**Key parameters:**
- `query` (required) — search string
- `count` — results to return (1-10)
- `freshness` — 'pd' (past day), 'pw' (week), 'pm' (month), 'py' (year)
- `country` — 2-letter code (e.g., 'US', 'DE')
- `search_lang` — ISO language code

**Quotas:** 2000 queries/month free tier

---

### coder
**Purpose:** Advanced coding assistance  
**Location:** `/home/node/clawd/skills/coder/`

**When to use:**
- Complex code generation
- Code review and debugging
- Architecture decisions
- Refactoring large codebases

**Features:**
- Multi-file context awareness
- Test generation
- Code explanation
- Best practices enforcement

---

### printable-gen
**Purpose:** Create print-ready digital downloads  
**Location:** `/home/node/clawd/skills/printable-gen/`

**When to use:**
- Etsy digital products (wall art, planners, coloring pages)
- PDF generation with proper bleed margins
- Mockup generation

**Key features:**
- A4, US Letter, A5 sizes
- JPG, PNG, PDF output
- Bleed margins for professional printing
- Batch processing support

**Critical rule:** ALWAYS write files DIRECTLY to `/home/node/.openclaw/workspace/` — sandbox persistence issues caused lost work in Feb 2026.

---

### nano-banana
**Purpose:** Lightweight task runner and automation  
**Location:** `/home/node/clawd/skills/nano-banana/`

**When to use:**
- Simple automation scripts
- File processing pipelines
- Quick data transformations
- Glue code between tools

**Features:**
- Bash-like syntax
- Built-in common operations
- Chainable commands

---

### nano-pdf
**Purpose:** Extract text and data from PDFs  
**Location:** `/home/node/clawd/skills/nano-pdf/`

**When to use:**
- Extracting text from PDF documents
- Parsing structured PDF data
- Converting PDFs to markdown/text

**Limitations:**
- Scanned/image PDFs need OCR (not included)
- Complex layouts may need manual cleanup

---

### etsy-listings / etsy-research / etsy-sales
**Purpose:** Etsy shop management for MyCozyDesk  
**Location:** `/home/node/clawd/skills/etsy-*`

**When to use:**
- **etsy-research:** Trend analysis, competitor research, seasonal opportunities
- **etsy-listings:** Generate SEO-optimized titles, tags, descriptions
- **etsy-sales:** Revenue tracking and sales analytics

**Workflow:**
1. Research trends → etsy-research
2. Create optimized listing → etsy-listings
3. Track performance → etsy-sales

---

### openai-image-gen
**Purpose:** Batch image generation via OpenAI API  
**Location:** `/app/skills/openai-image-gen/`

**When to use:**
- Generating product images for Etsy
- Creating visual assets in bulk
- A/B testing image variations

**Features:**
- Random prompt sampler
- Auto-generated gallery (index.html)
- Batch processing

**Cost:** ~$0.04-0.08 per image (DALL-E 3)

**CRITICAL:** Verify files exist immediately after generation. Use direct writes to workspace, not temp dirs.

---

### openai-whisper-api
**Purpose:** Audio transcription  
**Location:** `/app/skills/openai-whisper-api/`

**When to use:**
- Transcribing voice messages
- Converting audio notes to text
- Meeting recording transcription

**Supported formats:** mp3, mp4, mpeg, mpga, m4a, wav, webm

---

### weather
**Purpose:** Current weather and forecasts  
**Location:** `/app/skills/weather/`

**When to use:**
- Daily briefings
- Travel planning
- Event scheduling

**Features:**
- No API key required
- Current conditions + forecast
- Location by city name or coordinates

---

### xai (Grok)
**Purpose:** Research and analysis via xAI API  
**Location:** `/home/node/clawd/skills/xai/`

**Status:** ⚠️ BLOCKED from sandbox (Cloudflare 1010 error as of Feb 2026)

**Alternative:** Use Kimi (`moonshot/kimi-k2.5`) instead — has built-in web search, no Cloudflare issues.

---

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

<!-- antfarm:workflows -->
# Antfarm Workflows

Antfarm CLI (always use full path to avoid PATH issues):
`node ~/.openclaw/workspace/antfarm/dist/cli/cli.js`

Commands:
- Install: `node ~/.openclaw/workspace/antfarm/dist/cli/cli.js workflow install <name>`
- Run: `node ~/.openclaw/workspace/antfarm/dist/cli/cli.js workflow run <workflow-id> "<task>"`
- Status: `node ~/.openclaw/workspace/antfarm/dist/cli/cli.js workflow status "<task title>"`
- Logs: `node ~/.openclaw/workspace/antfarm/dist/cli/cli.js logs`

Workflows are self-advancing via per-agent cron jobs. No manual orchestration needed.
<!-- /antfarm:workflows -->

