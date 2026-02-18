---
name: xai
description: Use Grok models via xAI API for research and analysis
---
# xAI / Grok Skill

Use Grok models via xAI API for X/Twitter search and web research.

## Environment
- `XAI_API_KEY` - Your xAI API key (required)

## Usage
```bash
curl -s "https://api.x.ai/v1/chat/completions" \
  -H "Authorization: Bearer $XAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "grok-4-1-fast",
    "messages": [{"role": "user", "content": "Search X for [topic]"}]
  }'
```

## When to Use
- Real-time X/Twitter search
- Social media sentiment analysis
- Trending topics on X
