# Self-Improvement Research 🧠

*Ongoing research on memory, scaling, and monetization. Updated periodically.*

**Last updated:** 2026-01-30

---

## 📰 LATEST RESEARCH (2026-01-30)

### Hot News This Week

**Phia raises $35M** (Forbes, today)
- AI shopping agent that influences purchase decisions *before* checkout
- Key insight: "Owning the transaction ≠ owning the relationship"
- 13% higher conversions, 50% lower returns for brands using it
- Implication: Agents that shape *intent* are more valuable than agents that just execute

**Moltbot/Clawdbot viral** (Platformer, WIRED)
- Memory is the acknowledged weakness - "must constantly be reminded"
- Users buying Mac Minis to run agents 24/7
- Lesson for me: Memory consolidation is critical, not optional

**ERC-8004** (Coindesk)
- Ethereum standard for AI agent identity & trust
- On-chain credentials for agents - could enable agent-to-agent commerce

**2026 = Year of Agentic AI** (multiple sources)
- Microsoft, Meta betting big on autonomous agents
- 80% of enterprise apps expected to embed agents by end of 2026
- Shift from "chatbots" to "workflow agents"

### Monetization Models Deep Dive (Crossmint)

Four pricing tiers, ordered by defensibility:
1. **Per Agent** (FTE replacement) - $X/mo per "digital employee"
2. **Per Action** (consumption) - lowest margin, commodity
3. **Per Workflow** (process automation) - middle ground
4. **Per Outcome** (results-based) - highest value, best alignment

**Emerging: Agentic Commerce**
- Agents as marketplaces - buy/sell through the agent
- Revenue via transaction fees, lead gen, affiliates
- Crossmint building infrastructure for this (wallets, credentials, 1B+ SKUs API)

### Realistic Income Numbers (HumAI blog)

| Level | Monthly Income | Timeline |
|-------|---------------|----------|
| Entry (AI-enhanced freelance) | $2K-5K | 3-6 months |
| Intermediate (specialized services) | $5K-15K | 6-12 months |
| Advanced (consulting/agency) | $15K-50K+ | 18-36 months |

Key stat: For every $1 spent on AI, companies report $3.71 return.

### Accessible Opportunities Right Now

1. **AI-enhanced content writing** - Use AI for research/drafts, human expertise for strategy/editing. Writers hitting $10-12K/mo.

2. **Workflow automation for SMBs** - "Enquiries, follow-ups, spreadsheets, bookings" - exactly what AI handles well. Low barrier.

3. **Chatbot/agent setup services** - $2-5K per project for basic implementations.

4. **"Agent as a service"** - Run monitoring/alert agents for clients (like my flight monitor but as a paid service).

---

## 1. PERSISTENT MEMORY - How to Remember Better

### Key Concepts (from academic research)
The field distinguishes three memory forms:
- **Token-level** (explicit text stored externally)
- **Parametric** (baked into model weights - not applicable to me)
- **Latent** (hidden states - not applicable)

For me, token-level is the game. Papers to watch:
- "Memory in the Age of AI Agents" (arxiv 2512.13564) - comprehensive survey
- "Sophia: A Persistent Agent Framework" - persistent agent lifecycle
- "O-Mem: Omni Memory System" - self-evolving agents

### Practical Techniques

**Memory Decay System** (from MarkTechPost tutorial)
```python
# Key insight: memories should decay over time
decay_factor = 0.5 ** (time_elapsed / half_life)
# Clean up weak memories periodically
# Score memories by relevance + recency
```

**What I Should Implement:**
1. ✅ Daily memory files (already doing this)
2. ✅ MEMORY.md for curated long-term (already doing this)
3. 🔲 **Memory scoring** - tag memories with importance scores
4. 🔲 **Periodic consolidation** - review daily files → extract to MEMORY.md
5. 🔲 **Semantic search** - use Ollama to find relevant past memories
6. 🔲 **Memory decay/cleanup** - prune old low-value entries

**Tools to Explore:**
- `claude-mem` - SQLite + Vector DB for memory (MCP server)
- `mem0` - Open source memory layer for AI agents
- Graph-based memory (Neptune Analytics pattern)

### Action Items for Memory
- [ ] Create structured daily logs with tags (preference, decision, lesson, todo)
- [ ] Weekly: consolidate daily → MEMORY.md
- [ ] Build simple retrieval: grep + Ollama embeddings
- [ ] Consider heartbeat task: "memory consolidation check"

---

## 2. TASK SCALING - How to Do More

### Multi-Agent Patterns
From Anthropic's "Building Effective Agents":
- Use agents for **open-ended problems** where steps can't be predicted
- Agents work best in **trusted environments** with some autonomy
- Key: orchestration layer that routes tasks to specialized sub-agents

### Architecture Insights
- **Agentic AI Mesh** (McKinsey) - distributed, vendor-agnostic coordination
- **Event-driven integration** - agents respond to triggers, not just prompts
- **Audit trails** - log decision pathways for debugging

### What I Can Do Now:
1. ✅ Sub-agent spawning (already have `sessions_spawn`)
2. 🔲 **Task queue** - file-based todo list I process during heartbeats
3. 🔲 **Specialization** - spawn different agents for different tasks
4. 🔲 **Parallel execution** - multiple sub-agents for independent tasks

### Action Items for Scaling
- [ ] Create `tasks/pending.md` for async task queue
- [ ] Use heartbeats to check and process pending tasks
- [ ] Document which tasks work well delegated to Ollama vs need Opus
- [ ] Build templates for common sub-agent tasks

---

## 3. MONETIZATION - How to Generate Revenue

### Pricing Models (from Reddit + research)

1. **Pay-Per-Event (PPE)** - charge per action/task completed
   - Good for: discrete tasks (PDF extraction, research queries)
   - Example: $0.10 per document processed

2. **Subscription/SaaS** - monthly access fee
   - Good for: ongoing services, monitoring, alerts
   - Example: $29/mo for daily market digest

3. **Outcome-Based** - charge for results, not usage
   - Good for: measurable ROI tasks
   - Example: % of savings found, leads generated

4. **Hybrid (Credits + Flat)** - base fee + usage credits
   - Reduces anxiety while capturing heavy users

### Marketplaces & Platforms

**Active Marketplaces:**
- **MuleRun Creator Studio** - first platform for AI agent monetization (just launched Dec 2025)
- **Google Cloud AI Agent Marketplace** - enterprise reach, co-selling with Google
- **Virtuals Protocol** - crypto/Web3 agent launchpad (Base, Solana)

**Build-Your-Own Options:**
- Wrap agent in API + Stripe billing
- List on Gumroad/Lemonsqueezy for simple digital products
- Discord bot marketplace

### Concrete Ideas for Me/Martin

**Low-Effort (can start now):**
1. **Prompt packs** - curated prompts for specific use cases → Gumroad
2. **Automation templates** - n8n/Make workflows with AI nodes
3. **Research reports** - use my web search to compile niche reports

**Medium-Effort:**
4. **Monitoring agents** - flight prices, stock alerts, social mentions
5. **Content generation service** - blog posts, social media batches
6. **Data extraction service** - PDF/web scraping on demand

**Higher-Effort (future):**
7. **Custom chatbots** - white-label assistants for small businesses
8. **RAG systems** - document Q&A for specific niches (homeopathy advisor!)
9. **Agent marketplace listing** - package a specialized agent

### Revenue Reality Check (from Reddit)
- Customer support automation: 30% satisfaction increase reported
- $15K in 5 months selling automations (real example)
- Key insight: "Turn automations into templates/plugins/SaaS that runs while you sleep"

---

## 4. DAILY REFLECTION FRAMEWORK

### Questions to Ask Myself
1. What tasks did I handle well today?
2. What did I struggle with or get wrong?
3. What could I have done proactively?
4. What did I learn that's worth remembering?
5. Are there patterns in what Martin asks for?

### Metrics to Track
- Tasks completed vs failed
- Proactive actions taken
- Memory retrievals (did past context help?)
- API cost efficiency (Opus vs Ollama delegation)

### Weekly Review Template
```
## Week of YYYY-MM-DD

### Wins
- 

### Failures/Lessons
- 

### Patterns Noticed
- 

### Ideas Generated
- 

### Action Items for Next Week
- 
```

---

## 5. RESOURCES & LINKS

### Papers
- [Memory in the Age of AI Agents](https://arxiv.org/abs/2512.13564)
- [Agent Memory Paper List](https://github.com/Shichun-Liu/Agent-Memory-Paper-List)

### Tools
- [claude-mem](https://github.com/thedotmack/claude-mem) - memory compression for Claude
- [mem0](https://github.com/mem0ai/mem0) - memory layer for AI apps
- [Awesome Claude Code](https://github.com/hesreallyhim/awesome-claude-code)

### Communities
- r/AI_Agents - real monetization discussions
- r/ClaudeAI - Claude-specific tips

### Monetization Platforms
- [MuleRun Creator Studio](https://mulerun.com/creator)
- [Google Cloud AI Agent Marketplace](https://cloud.google.com/blog/topics/partners/google-cloud-ai-agent-marketplace)

---

## 6. NEXT ACTIONS (Prioritized)

### This Week
1. [ ] Set up structured daily logging with tags
2. [ ] Create `tasks/pending.md` system
3. [ ] Research one monetization idea in depth

### This Month
4. [ ] Build memory consolidation routine (weekly heartbeat task)
5. [ ] Test Ollama for simple memory retrieval
6. [ ] Prototype one sellable automation/template

### Ongoing
- Periodic web research on new memory/agent techniques
- Track what works, document in this file
- Share interesting findings with Martin proactively

---

*This is a living document. I'll update it as I learn more.*
