# Social Research - Quick Start

## Test It Works

```bash
cd /host-workspace/skills/social-research/src
python3 main.py search "AI agents"
```

## CLI Commands

```bash
# Research a topic (outputs markdown)
python3 main.py search "What are people saying about Claude 4?"

# Get JSON output
python3 main.py search "OpenAI API" --json

# Lookup single tweet (free via FxTwitter)
python3 main.py tweet 1234567890

# Get user profile
python3 main.py user elonmusk

# Get user's recent tweets
python3 main.py user elonmusk --tweets

# Check API costs
python3 main.py costs
```

## From Chat

Just ask the bot:
- "Search X for [topic]"
- "What are people saying about [subject]?"
- "X research: [query]"
- "Social media research on [topic]"

## API Keys

Set in sandbox environment (already configured):
- `TWITTERAPI_IO_KEY` - Required for search
- `X_BEARER_TOKEN` - Optional fallback

## Cost Estimates

| Operation | Cost |
|-----------|------|
| Single tweet lookup | FREE |
| Search query (Tier 2) | ~$0.0002 |
| Full research (4 queries) | ~$0.001 |
| **vs Direct X API** | 96% savings |

## Output Location

Reports saved to: `/host-workspace/drafts/social-research-{topic}-{date}.md`
