# ADR-004: LLM for Conversation Intelligence

**Date:** 2026-02-18  
**Status:** Accepted

---

## DECISION
Use **GPT-4o-mini** as the primary LLM for conversation intelligence, with **Claude 3.5 Haiku** as fallback/alternate option.

---

## CONTEXT
We need an LLM to:
- Understand caller intent (appointment, FAQ, message)
- Generate natural Bulgarian responses
- Decide on actions (book appointment, record message, answer FAQ)
- Maintain conversation context within a call

Requirements:
- **Bulgarian language support:** Must understand and generate fluent Bulgarian
- **Latency:** <2s response time (target <1s)
- **Cost:** <€0.05 per call (avg 4-6 LLM calls per call)
- **Structured output:** Return JSON with intent + response + action
- **Context window:** ≥8K tokens (to include business FAQs + calendar + conversation history)

---

## OPTIONS

### Option 1: GPT-4o-mini (OpenAI) — **CHOSEN (PRIMARY)**
**Model:** gpt-4o-mini (128K context, multimodal)  
**Bulgarian support:** Excellent (GPT-4 class quality for Bulgarian)

**Pros:**
- **Best Bulgarian quality** among affordable models (better than GPT-3.5)
- **Structured output:** Native JSON mode support
- **Low latency:** ~500-1500ms (avg ~800ms)
- **128K context window** (overkill for our needs, but future-proof)
- **Cost:** $0.15/1M input tokens, $0.60/1M output tokens
- **Function calling:** Can define tools for booking, FAQs, etc.

**Cons:**
- More expensive than GPT-3.5 Turbo (~3x)
- OpenAI vendor lock-in

**Cost per call (4-6 LLM turns):**
- Input: ~1000 tokens/turn (business context + conversation) × 5 = 5K tokens
- Output: ~200 tokens/turn × 5 = 1K tokens
- **Total: 5K input + 1K output = $0.0013/call = €0.0012/call**

**Latency:** ~800ms average (acceptable for conversational flow)

**Verdict:** Best balance of quality, cost, and latency.

---

### Option 2: Claude 3.5 Haiku (Anthropic) — **CHOSEN (FALLBACK)**
**Model:** claude-3-5-haiku-20241022 (200K context)  
**Bulgarian support:** Excellent (on par with GPT-4o-mini)

**Pros:**
- **Same quality as GPT-4o-mini** for Bulgarian
- **200K context window** (even bigger, not needed but nice)
- **Lower cost:** $0.80/1M input + $4.00/1M output (wait, this is MORE expensive)
- **Better at nuanced conversation** (Anthropic's strength)
- **Structured output:** Via prompt engineering (no native JSON mode yet)

**Cons:**
- **Cost:** Actually MORE expensive than GPT-4o-mini for output tokens
  - $0.80 input + $4.00 output = **$0.0044/call** (3.4x more than GPT-4o-mini)
- No native JSON mode (must parse from markdown code blocks)

**Corrected cost per call:**
- 5K input + 1K output = (5 × 0.8 + 1 × 4) / 1000 = **$0.0044/call = €0.004/call**

**Verdict:** More expensive than GPT-4o-mini for our use case. Use as fallback if OpenAI has outages.

---

### Option 3: GPT-3.5 Turbo (OpenAI)
**Bulgarian support:** Good (but noticeably worse than GPT-4 class)

**Pros:**
- **Cheapest:** $0.50/1M input, $1.50/1M output
- Fast (~500ms)

**Cons:**
- **Lower Bulgarian quality** (more "translationese", awkward phrasing)
- Worse at multi-turn conversations (loses context)
- Less reliable intent classification

**Cost per call:**
- 5K input + 1K output = **$0.004/call = €0.0037/call**

**Verdict:** Saves ~€0.002/call vs GPT-4o-mini, but quality drop is noticeable. Not worth it.

---

### Option 4: Llama 3.1 70B (Self-Hosted)
**Bulgarian support:** Good (multilingual fine-tune)

**Pros:**
- **Free variable costs** (just GPU inference)
- Open source (Meta license, commercial OK)

**Cons:**
- **Requires GPU:** 70B model needs A100 80GB or 2× 4090 (~€1000-2000/month hosting)
- **Setup complexity:** vLLM/TGI deployment, model quantization
- **Latency:** ~1-2s with quantization (slower than GPT-4o-mini)
- **Bulgarian quality:** Worse than GPT-4o-mini (not fine-tuned specifically for Bulgarian)

**Cost analysis:**
- GPU instance: Hetzner EX101 (2× RTX 4090) = €500/mo
- At 1000 calls/month: **€0.50/call** → 400x more expensive than GPT-4o-mini
- Break-even: ~40,000 calls/month (unrealistic for Phase 1)

**Verdict:** Not viable for MVP. Consider for Phase 3+ if we hit 10,000+ calls/month.

---

### Option 5: Llama 3.1 8B (Self-Hosted on CPU)
**Bulgarian support:** Decent (but weaker than 70B)

**Pros:**
- Runs on CPU (no GPU needed)
- Open source

**Cons:**
- **Quality:** Significantly worse than GPT-4o-mini for Bulgarian
- **Latency:** 3-5s on CPU (unacceptable for real-time calls)
- **Hallucinations:** More frequent than larger models

**Verdict:** Quality too low for production. Maybe for development testing.

---

### Option 6: Mixtral 8x7B (Self-Hosted)
**Bulgarian support:** Good (multilingual)

**Pros:**
- Smaller than Llama 70B, fits on single 4090
- Good quality for non-English languages

**Cons:**
- Still requires GPU (~€250/mo)
- Break-even: ~20,000 calls/month
- Worse Bulgarian than GPT-4o-mini

**Verdict:** Same issue as Llama — not cost-effective at MVP scale.

---

## CHOSEN

### Primary: GPT-4o-mini
**Why:**
- Best quality for Bulgarian at this price point
- Native JSON mode (reliable structured output)
- Fast (800ms avg latency)
- Cheapest per call: **€0.0012**

### Fallback: Claude 3.5 Haiku
**Why:**
- Comparable quality to GPT-4o-mini
- Use if OpenAI has outages or rate limits
- More expensive (€0.004/call) but acceptable for redundancy

---

## CONSEQUENCES

### Positive:
- High-quality Bulgarian conversations from day 1
- Low cost per call (<€0.002 even with fallback)
- Fast iteration (API-based, no infrastructure)
- Structured output simplifies orchestrator logic

### Negative:
- Vendor dependency (OpenAI + Anthropic)
- Cost scales linearly with call volume (but €0.0012/call is acceptable)

### Mitigation:
- Monitor token usage per call (alert if >10K tokens/call)
- Implement prompt caching (reuse business context across calls)
- If we hit 50,000+ calls/month, revisit self-hosted LLM (break-even point)

---

## IMPLEMENTATION NOTES

### System Prompt Structure
```
You are a helpful Bulgarian-language AI assistant for [Business Name].

BUSINESS INFO:
- Name: {business.name}
- Type: {business.type}
- Hours: {business_hours}

KNOWLEDGE BASE (FAQs):
{faq_entries}

CALENDAR AVAILABILITY (next 7 days):
{calendar_slots}

YOUR JOB:
1. Understand what the caller wants
2. Answer FAQs naturally in Bulgarian
3. Book appointments if slots available
4. Take messages if you can't help

RESPOND IN JSON:
{
  "intent": "appointment" | "faq" | "message" | "unknown",
  "response": "Natural Bulgarian response here",
  "action": {
    "type": "offer_slots" | "confirm_booking" | "record_message" | null,
    "data": {...}
  }
}
```

### API Call (GPT-4o-mini)
```typescript
// server/src/services/llm.ts
import OpenAI from 'openai';

const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

export async function getConversationResponse(
  businessContext: BusinessContext,
  conversationHistory: Message[]
): Promise<ConversationResponse> {
  const response = await openai.chat.completions.create({
    model: 'gpt-4o-mini',
    messages: [
      { role: 'system', content: buildSystemPrompt(businessContext) },
      ...conversationHistory
    ],
    response_format: { type: 'json_object' },  // Enforce JSON output
    temperature: 0.7,
    max_tokens: 300
  });
  
  const content = response.choices[0].message.content;
  return JSON.parse(content);
}
```

### Fallback Logic
```typescript
async function getLLMResponse(...args) {
  try {
    return await getGPT4oMiniResponse(...args);
  } catch (error) {
    if (isRateLimitError(error)) {
      logger.warn('OpenAI rate limit, switching to Claude');
      return await getClaudeHaikuResponse(...args);
    }
    throw error;
  }
}
```

---

## PROMPT OPTIMIZATION

### Techniques to reduce tokens:
1. **Compress FAQs:** Only include top 10 most relevant (via semantic search)
2. **Summarize conversation:** After 5+ turns, summarize history to save tokens
3. **Cache business context:** Use OpenAI prompt caching (50% discount on cached tokens)

### Estimated savings:
- Prompt caching: ~50% reduction on business context = **€0.0008/call**
- FAQ filtering: ~30% reduction on knowledge base = **€0.0010/call**

---

## QUALITY MONITORING

### Metrics to track:
- Intent classification accuracy (manual review sample of 50 calls/week)
- Response naturalness (business owner feedback)
- Hallucination rate (AI making up info not in FAQs)

### Acceptance criteria:
- Intent accuracy: >90%
- Response naturalness: 7/10 rating from native speakers
- Hallucination rate: <5%

### Fallback if quality drops:
- Try GPT-4o (full model) — 10x more expensive but best quality
- Add few-shot examples to system prompt
- Fine-tune GPT-3.5 on Bulgarian call transcripts (future)

---

## COST PROJECTIONS

### Phase 1 (50 businesses, 500 calls/day)
- 500 calls × €0.0012 = **€0.60/day = €18/month**
- LLM cost per business: **€0.36/month**

### Phase 2 (500 businesses, 5000 calls/day)
- 5000 calls × €0.0012 = **€6/day = €180/month**
- LLM cost per business: **€0.36/month**

**Conclusion:** LLM costs are negligible compared to revenue (€49-99/mo per business).

---

## ALTERNATIVES IF THIS FAILS

### If cost becomes prohibitive (>€0.05/call):
1. **Switch to GPT-3.5 Turbo** (accept quality drop)
2. **Self-host Llama 3.1 70B** (if >40K calls/month)
3. **Hybrid:** Use GPT-4o-mini for first turn (intent), GPT-3.5 for rest

### If quality is insufficient:
1. **Upgrade to GPT-4o** (10x cost but best quality)
2. **Fine-tune GPT-3.5** on Bulgarian conversation data
3. **Wait for GPT-5 / better Bulgarian models**

---

## REFERENCES
- OpenAI pricing: https://openai.com/pricing
- Claude pricing: https://www.anthropic.com/api
- GPT-4o-mini benchmarks: https://openai.com/index/gpt-4o-mini-advancing-cost-efficient-intelligence/
