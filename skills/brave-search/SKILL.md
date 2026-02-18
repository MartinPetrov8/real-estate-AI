---
name: brave-search
description: Web search via Brave Search API
---
# Brave Search Skill

Web search via Brave Search API.

## Environment
- `BRAVE_API_KEY` - Your Brave API key (required)

## Usage
```bash
curl -s "https://api.search.brave.com/res/v1/web/search?q=YOUR_QUERY" \
  -H "X-Subscription-Token: $BRAVE_API_KEY"
```

## When to Use
- Fast web search without browser
- Finding current information
- Research tasks
