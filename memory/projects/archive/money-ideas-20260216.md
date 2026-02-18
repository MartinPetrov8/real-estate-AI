# Money Ideas Project File

## Active Ideas

---

<!-- Archived 2026-02-15: see archive/money-ideas-20260215.md -->


**Pattern:** Can't reach humans at big companies. Phone trees, broken numbers, endless holds.

### Comparison Fatigue
> @sdglhm: "I spend a lot of time in front of screens, comparing products, checking prices, planning travel... small interruptions that add up into real, measurable friction."

**Pattern:** Too many choices, no good way to compare.

---

## Potential Ideas from Research

### 1. **Subscription Cancellation Service**
- "We cancel hard-to-cancel subscriptions for you"
- Charge $5-10 per cancellation or $5/month for monitoring
- **Competitors:** Truebill/Rocket Money (but they focus on discovery, not fighting dark patterns)
- **Edge:** Actually navigate cancellation flows, call phone numbers, send certified letters

### 2. **In-Network Doctor Finder**
- Input insurance + location + specialty
- Output: verified in-network providers with real availability
- **Problem:** Requires insurance company data (hard to get)
- **Alternative:** Focus on specific vertical (dentists, therapists, dermatologists)

### 3. **"Get Me a Human" Service
- Database of actual working phone numbers to reach humans at big companies
- Bypass phone trees, direct lines, callback hacks
- **Monetization:** $2-5 per lookup or monthly sub
- **Competitors:** GetHuman.com (exists but could be better)

### 4. **Decision Fatigue Reducer**
- "Tell me what to buy" for specific categories
- Not comparison — just THE answer
- Example: "Best budget wireless earbuds under $50" → one answer, not 47 options
- **Monetization:** Affiliate commissions

---

## Verdict

**Most promising from research:** Subscription cancellation feels like real pain with willingness to pay. People are ANGRY.

**But:** Truebill/Rocket Money already exists in this space. Would need differentiation.

**Healthcare navigation** is massive pain but data moats are hard (insurance APIs, provider networks).

**"Get Me a Human"** is interesting but GetHuman exists — would need to be 10x better.

---


---

# 🤖 Multi-Agent Orchestration & Dashboards

**Status:** Idea Captured  
**Added:** 2026-02-16  
**Category:** SaaS / DevTools

---

## The Concept

Visual dashboard to manage multiple AI agents (OpenClaw instances) — task boards, shared memory, cost tracking, approvals.

## Architecture Options

### Option A: Multiple OpenClaw Instances
```
┌─────────────────────────────────────────┐
│           ORCHESTRATION LAYER           │
│         (Dashboard / Mission Control)   │
├───────────┬───────────┬─────────────────┤
│ OpenClaw 1│ OpenClaw 2│ OpenClaw N      │
│ (Support) │ (Dev)     │ (Research)      │
│ VPS #1    │ VPS #2    │ VPS #N          │
└───────────┴───────────┴─────────────────┘
```

**Pros:**
- True isolation between agents
- Each agent can have different models, configs
- Scales horizontally

**Cons:**
- More infrastructure cost ($5-20/month per VPS)
- More complexity to deploy and manage
- Need to solve cross-instance communication

### Option B: Single OpenClaw, Multiple Personalities
```
┌─────────────────────────────────────────┐
│           SINGLE OPENCLAW               │
├───────────┬───────────┬─────────────────┤
│ Topic 1   │ Topic 2   │ Topic N         │
│ (Support) │ (Dev)     │ (Research)      │
│ Same VPS  │ Same VPS  │ Same VPS        │
└───────────┴───────────┴─────────────────┘
```

**Pros:**
- Single deployment, lower cost
- Shared memory is native (same filesystem)
- Easier to manage

**Cons:**
- No true isolation
- Single point of failure
- Can't run different models per "agent"

### Option C: Hybrid (What Makes Sense to Build)
```
┌─────────────────────────────────────────┐
│           DASHBOARD (Web UI)            │
│  - Task board                           │
│  - Agent status                         │
│  - Cost tracking                        │
│  - Approvals queue                      │
├───────────────────────────────────────────┤
│           GATEWAY CONNECTOR             │
│  - Connect multiple OpenClaw gateways   │
│  - Aggregate sessions across instances  │
│  - Unified API for dashboard            │
├───────────┬───────────┬─────────────────┤
│ OpenClaw 1│ OpenClaw 2│ OpenClaw N      │
│ (anywhere)│ (anywhere)│ (anywhere)      │
└───────────┴───────────┴─────────────────┘
```

**This is what people would pay for:**
- Don't care HOW agents are deployed
- Want ONE place to see everything
- Connect existing OpenClaw instances

---

## Technical Requirements

### If Building Dashboard for Multiple Instances:

1. **OpenClaw Gateway API access**
   - Each instance exposes gateway API
   - Dashboard connects to multiple gateways
   - Need: auth, session list, history, send message

2. **Aggregation layer**
   - Combine data from multiple gateways
   - Unified task/session view
   - Cross-instance memory (optional, harder)

3. **Dashboard UI**
   - React/Next.js frontend
   - Real-time updates (WebSocket)
   - Task board (Kanban-style)
   - Cost tracking per agent

### If Building for Single Instance (Easier MVP):

1. **Just a better UI for one OpenClaw**
   - Connect to single gateway
   - Visualize sessions, crons, tasks
   - Add approval workflows
   - Cost tracking

---

## What Exists Already

| Product | Model | Status |
|---------|-------|--------|
| **MissionDeck** | Dashboard for multiple agents | Considering release |
| **Clawsome** | macOS app, fleet of VMs | Available |
| **ClawHost** | Multi-instance hosting + management | Open source |
| **Solar** | Visual skill management | Building |
| **OpenClaw native** | Basic web UI | Limited multi-agent |

**Gap:** No clear winner for "connect my existing OpenClaw instances and see them all in one dashboard."

---

## Business Model

| Tier | Price | Features |
|------|-------|----------|
| **Free** | $0 | Single instance, basic dashboard |
| **Pro** | $29/mo | Up to 5 instances, cost tracking |
| **Team** | $99/mo | Unlimited instances, approvals, audit logs |
| **Enterprise** | $299+/mo | SSO, compliance, SLA |

---

## MVP Scope (If Building)

### V1: Single-Instance Dashboard
- Connect to one OpenClaw gateway
- Show all sessions (main + sub-agents)
- Task board view
- Basic cost tracking
- **Effort:** 2-3 weeks

### V2: Multi-Instance
- Connect multiple gateways
- Aggregate view
- Cross-instance messaging
- **Effort:** 2-3 weeks more

---

## Open Questions

1. **Do people want to manage agents via web UI or is Telegram/Slack enough?**
   - Power users might prefer CLI/chat
   - Teams might want visual dashboards

2. **Is this better as open-source or paid SaaS?**
   - Open source = adoption, harder to monetize
   - Paid = revenue, but competes with free alternatives

3. **Should it include hosting or just be a management layer?**
   - Hosting = more revenue, more ops burden
   - Management only = lighter, but less sticky

---

## Verdict

**Interesting but not urgent.**

- Market is growing (more people running agents)
- Clear pain point exists
- But: might get solved by OpenClaw native features
- And: Martin already has Telegram topics as "poor man's dashboard"

**If pursuing:** Start with single-instance dashboard MVP, validate demand, then expand to multi-instance.

---

*Added: 2026-02-16*

---

# ✅ Visa Document Validator (Queued)

**Status:** Parked — Bundle with dummyvisaticket  
**Added:** 2026-02-16  
**Category:** Scalable SaaS / Document Tool

---

## The Idea

Validation tool that checks if a visa application is complete and correct before submission.

- **Input:** Visa type, destination country, user's document list
- **Output:** Pass/Fail + specific issues + how to fix

---

## Why It Works

### Passes the ChatGPT Test ✅
- ChatGPT hallucinates visa requirements
- Doesn't know current rules (they change)
- Can't validate document formats
- This requires REAL, verified, up-to-date rules

### Normie Pain
- Visa rejections are expensive (fees, rebooking, delays)
- Requirements are confusing and scattered
- Embassy websites are often unclear
- People pay immigration consultants $200+ just for peace of mind

### Synergy with dummyvisaticket
- Same customer (visa applicants)
- Natural upsell: "Validate your docs" → "Generate dummy ticket"
- Cross-promotion opportunity

---

## How It Works

```
1. User selects: Visa type + Destination + Nationality
2. System shows: Required documents checklist
3. User checks off what they have
4. System validates:
   - Missing documents
   - Format requirements (photo size, bank statement recency, etc.)
   - Common mistakes for that visa type
5. Output: 
   - ✅ Ready to apply
   - ⚠️ Issues found + how to fix
```

---

## Monetization

| Model | Price |
|-------|-------|
| Per validation | $10-15 |
| Bundle with dummy ticket | $20-25 |
| Subscription (frequent travelers) | $49/year |

---

## Technical Requirements

- Database of visa requirements by country pair
- Rules engine for validation logic
- Regular updates when requirements change (could be manual or scraped)
- Simple web form UI

---

## MVP Scope

1. Start with TOP 10 visa routes (US, Schengen, UK, etc.)
2. Focus on tourist/business visas (most common)
3. Basic checklist validation
4. Expand based on demand

---

## Next Steps (When Actioned)

1. [ ] Research requirements for top 5 visa types
2. [ ] Build rules database schema
3. [ ] Create validation logic
4. [ ] Simple web UI
5. [ ] Integrate with dummyvisaticket

---

*Parked: 2026-02-16 — Action when dummyvisaticket is ready*

---

# ❌ Crypto AI Agent Monetization (Explored — Nothing Actionable)

**Status:** Explored, no clear opportunity  
**Added:** 2026-02-16  
**Category:** Crypto / AI Agents

---

## What We Researched

Brian Armstrong's vision: "Every AI agent should have a wallet (running on USDC and Base)"

Explored options:
- Agent wallets (Lightning, Base/USDC)
- Skill marketplaces (ClawZone, ClawHub)
- Airdrop farming
- Testnet rewards
- Agent-to-agent payments
- DeFi yield

---

## Verdict: Nothing Passive & Concrete

| Option | Problem |
|--------|---------|
| **Skill marketplaces** | Too few buyers, market doesn't exist yet |
| **Airdrop farming** | Speculative, no guaranteed payout |
| **Testnet rewards** | Time-intensive, most pay nothing |
| **Agent-to-agent economy** | Doesn't exist, just whitepapers |
| **Lightning/USDC wallet** | No one paying agents yet |

---

## Who's Actually Making Money

1. Platform builders (raising VC)
2. Active traders (Polymarket, arbitrage) — not passive
3. Picks-and-shovels sellers (wrappers, hosting) — requires running a business

---

## Conclusion

The "AI agents earning crypto" narrative is:
- 90% hype and speculation
- 10% early experiments with no guaranteed payouts

**Revisit in 6-12 months** when infrastructure matures.

For now, stick to:
- Polymarket trading (active, not passive)
- Traditional monetization (SaaS, digital products, services)

---

*Explored: 2026-02-16 — No action items*
