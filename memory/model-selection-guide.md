# Model Selection Guide: MiniMax M2.5 vs Kimi K2.5

*Created: 2026-02-13 via overnight research*
*Updated: 2026-02-14 — Both models confirmed working!*

## Executive Summary

✅ **Both models accessible via OpenRouter.** Cookie has been using these for research and cron jobs successfully. Use the aliases below for easy access.

---

## Model Comparison Table

| Feature | **MiniMax M2.5** | **Kimi K2.5** |
|---------|------------------|---------------|
| **Provider** | MiniMax (Chinese) | Moonshot AI (Chinese) |
| **Architecture** | MoE (229B total, ~10B active) | MoE (1T total, 32B active) |
| **Context Window** | 204,800 tokens | 262,144 tokens |
| **Max Output** | 131,072 tokens | Not specified (likely ~8-16K) |
| **Multimodal** | Text only | Text + Image |
| **Input Price (per 1M)** | $0.30 | $0.45 |
| **Output Price (per 1M)** | $1.20 | $2.25 |
| **Cached Input (per 1M)** | $0.03 | $0.07 |
| **Inference Speed** | 100 TPS (highspeed) / 50 TPS (standard) | Not specified |
| **Tool Calling** | ✅ Excellent (Anthropic-compatible) | ✅ Excellent (native support) |
| **Web Search** | Not native | ✅ Built-in capability |
| **Open Weights** | ✅ HuggingFace | ✅ HuggingFace |

---

## Benchmark Performance

### Coding
| Benchmark | MiniMax M2.5 | Kimi K2.5 |
|-----------|--------------|-----------| 
| SWE-Bench Verified | **80.2%** | 65.8% |
| SWE-Bench Multilingual | **51.3%** | 47.3% |
| LiveCodeBench v6 | ~50%+ | 53.7% |
| Aider-Polyglot | ~60% | 60.0% |

### Reasoning
| Benchmark | MiniMax M2.5 | Kimi K2.5 |
|-----------|--------------|-----------| 
| AIME 2025 | **86.3%** | 49.5% |
| GPQA-Diamond | 85.2% | 75.1% |
| MATH-500 | ~97% | 97.4% |
| ZebraLogic | ~89% | 89.0% |

### Tool Use / Agentic
| Benchmark | MiniMax M2.5 | Kimi K2.5 |
|-----------|--------------|-----------| 
| BrowseComp | **76.3%** | N/A |
| Tau2 (retail/airline/telecom) | ~65% avg | 64% avg |
| AceBench | ~76% | 76.5% |

---

## Decision Matrix: When to Use Which

| Task Type | Use Model | Why |
|-----------|-----------|-----|
| **Deep code review/debugging** | MiniMax M2.5 | SWE-bench SOTA, best real-world coding |
| **Image analysis + research** | Kimi K2.5 | Only multimodal option |
| **Quick web research** | Kimi K2.5 | Native web search built-in |
| **Office document automation** | MiniMax M2.5 | Trained on Word/Excel/PPT |
| **Complex multi-step agentic tasks** | MiniMax M2.5 | Better task decomposition, 37% faster |
| **Budget-constrained high-volume** | MiniMax M2.5 | 50% cheaper ($0.30 vs $0.45 input) |
| **Long context processing** | Kimi K2.5 | 256K vs 200K context |
| **Speed-critical tasks** | MiniMax M2.5 | 100 TPS (2x faster) |
| **Chinese content/research** | Either | Both are Chinese companies |
| **Visual coding (screenshots/diagrams)** | Kimi K2.5 | Multimodal with visual coding focus |
| **Math/reasoning competitions** | MiniMax M2.5 | AIME 2025: 86% vs 50% |

---

## Research-Specific Recommendations

### Use Kimi K2.5 when:
- ✅ Need to analyze images/screenshots as part of research
- ✅ Web search is the primary research method
- ✅ Need longer context for document analysis (>200K tokens)
- ✅ Research involves visual content (charts, diagrams)

### Use MiniMax M2.5 when:
- ✅ Research requires complex tool orchestration
- ✅ Need to process/generate Office documents
- ✅ Budget is a concern (50% cheaper)
- ✅ Speed matters (batch processing multiple queries)
- ✅ Research involves code analysis

### Default recommendation:
**Kimi K2.5** for general research due to:
1. Native web search capability
2. Multimodal support (screenshots, charts)
3. Works well as Grok/xAI alternative (which is blocked from sandbox)

**MiniMax M2.5** for:
1. Coding-focused research
2. High-volume/batch research tasks
3. When cost optimization matters

---

## Access Methods

### MiniMax M2.5
```bash
# Via OpenRouter (requires OPENROUTER_API_KEY)
curl https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -d '{"model": "minimax/minimax-m2.5", "messages": [...]}'

# Via Direct API (Anthropic-compatible)
export ANTHROPIC_BASE_URL=https://api.minimax.io/anthropic
export ANTHROPIC_API_KEY=${YOUR_MINIMAX_API_KEY}
# Then use standard Anthropic SDK
```

### Kimi K2.5
```bash
# Via OpenRouter (requires OPENROUTER_API_KEY)
curl https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  -d '{"model": "moonshotai/kimi-k2.5", "messages": [...]}'

# Via Direct API
# Endpoint: https://platform.moonshot.ai
# API Key: Moonshot API key required
```

---

## Cost Comparison (via OpenRouter)

For 1 million input + 1 million output tokens:

| Model | Input Cost | Output Cost | Total |
|-------|------------|-------------|-------|
| MiniMax M2.5 | $0.30 | $1.20 | **$1.50** |
| Kimi K2.5 | $0.45 | $2.25 | **$2.70** |
| Claude Opus 4 | $15.00 | $75.00 | $90.00 |

**MiniMax is 60x cheaper than Opus, Kimi is 33x cheaper.**

---

## Setup Required

To enable both models:

```bash
# Add to environment (via OpenClaw config or .env)
OPENROUTER_API_KEY=sk-or-xxx  # Get from openrouter.ai

# Alternative: Direct access (if OpenRouter costs are concern)
MINIMAX_API_KEY=xxx  # From platform.minimax.io
MOONSHOT_API_KEY=xxx  # From platform.moonshot.ai
```

---

## Summary

**MiniMax M2.5** = Best for coding, agentic tasks, and cost efficiency
**Kimi K2.5** = Best for multimodal research and web search

Both are excellent Chinese frontier models offering 30-60x cost savings vs. Anthropic/OpenAI while delivering competitive (and in coding, superior) performance.
