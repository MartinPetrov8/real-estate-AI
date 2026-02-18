---
name: social-research
description: >
  Cost-optimized social media research agent. Searches X/Twitter for real-time perspectives,
  dev discussions, product feedback, breaking news, and expert opinions. Uses tiered API
  strategy (cheap→expensive) with caching to minimize costs while maximizing signal.
  
  Triggers: "search x for", "what are people saying about", "x research", "twitter research",
  "social media research", "check twitter", "/x-research", "what's twitter saying about"
  
  NOT for: posting tweets, account management, historical archive beyond 7 days (requires Pro tier)
---

# Social Media Research Skill

Agentic research over X/Twitter with cost-optimized API tiering. Decomposes research questions
into targeted searches, follows threads, deep-dives linked content, and synthesizes sourced briefings.

## API Tier Strategy

Always try the cheapest working option first:

| Tier | API | Cost | Use For |
|------|-----|------|---------|
| **1 (Free)** | FxTwitter | $0 | Single tweet lookups (when you have tweet ID) |
| **2 (Cheap)** | TwitterAPI.io | $0.15/1K tweets | Search, profiles, user timelines |
| **3 (Expensive)** | Official X API | ~$3-10/1K tweets | Fallback when Tier 2 fails |

### Tier Cascade by Operation

| Operation | Try First | Fallback |
|-----------|-----------|----------|
| **Search** | Tier 2 (TwitterAPI.io) | Tier 3 (X API) |
| **Single tweet lookup** | Tier 1 (FxTwitter) | Tier 2 → Tier 3 |
| **Profile lookup** | Tier 2 | Tier 3 |
| **Thread expansion** | Tier 1 (if have IDs) | Tier 2 |
| **User timeline** | Tier 2 | Tier 3 |

## Environment Variables

```bash
TWITTERAPI_IO_KEY    # Required: TwitterAPI.io key (Tier 2)
X_BEARER_TOKEN       # Optional: Official X API (Tier 3 fallback)
```

## Research Loop

### 1. Decompose the Question into Queries

Turn the research question into 2-4 keyword queries covering different angles:

- **Core query**: Direct keywords for the topic
- **Expert voices**: Known experts if relevant (e.g., `from:karpathy` for AI topics)
- **Pain points**: `(broken OR bug OR issue OR problem)`
- **Positive signal**: `(shipped OR love OR works OR benchmark)`
- **Resources**: Posts sharing links (filter by has:links or url:github.com)

**Query optimization tips:**
- Keep queries short (3-6 keywords work best)
- Use `lang:en` unless researching non-English communities
- Add `-RT` or equivalent to filter retweets
- Start broad, then refine based on signal/noise ratio

### 2. Search Using Tiered APIs

#### Tier 2: TwitterAPI.io (Primary - use this first)

```bash
curl -s "https://api.twitterapi.io/twitter/tweet/advanced_search?query=ENCODED_QUERY&queryType=Latest" \
  -H "X-API-Key: $TWITTERAPI_IO_KEY" \
  | python3 -c "
import json, sys
data = json.load(sys.stdin)
tweets = data.get('tweets', [])
for t in tweets:
    user = t.get('author', {})
    metrics = t.get('legacy', {}).get('favorite_count', 0)
    print(f'@{user.get(\"userName\",\"?\")} | {metrics}L | https://x.com/{user.get(\"userName\",\"?\")}/status/{t.get(\"id\")}')
    print(f'  {t.get(\"text\",\"\")[:280]}')
    print()
"
```

#### Tier 3: Official X API (Fallback)

```bash
curl -s -H "Authorization: Bearer $X_BEARER_TOKEN" \
  "https://api.x.com/2/tweets/search/recent?query=ENCODED_QUERY&max_results=100&tweet.fields=created_at,public_metrics,author_id,conversation_id,entities&expansions=author_id&user.fields=username,name,public_metrics&sort_order=relevancy" \
  | python3 -c "
import json, sys
data = json.load(sys.stdin)
users = {u['id']: u for u in data.get('includes', {}).get('users', [])}
for t in data.get('data', []):
    u = users.get(t['author_id'], {})
    m = t['public_metrics']
    print(f'@{u.get(\"username\",\"?\")} | {m[\"like_count\"]}L {m.get(\"impression_count\",0)}I | https://x.com/{u.get(\"username\",\"?\")}/status/{t[\"id\"]}')
    print(f'  {t[\"text\"][:280]}')
    print()
"
```

### 3. Follow High-Signal Threads

When a tweet has high engagement (>50 likes) or interesting replies, fetch the full thread:

#### Using FxTwitter (Free - for individual tweets)
```bash
curl -s "https://api.fxtwitter.com/username/status/TWEET_ID" \
  | python3 -c "
import json, sys
data = json.load(sys.stdin)
tweet = data.get('tweet', {})
print(f'@{tweet.get(\"author\",{}).get(\"screen_name\")}:')
print(tweet.get('text'))
print(f'Likes: {tweet.get(\"likes\",0)} | Retweets: {tweet.get(\"retweets\",0)}')
"
```

#### Thread Expansion (Tier 2)
```bash
curl -s "https://api.twitterapi.io/twitter/tweet/replies?tweetId=TWEET_ID" \
  -H "X-API-Key: $TWITTERAPI_IO_KEY"
```

### 4. Deep-Dive Linked Content

When tweets link to GitHub repos, blog posts, or docs, use WebFetch to read the content.
Prioritize links that:
- Multiple tweets reference
- Come from high-engagement tweets
- Point to GitHub repos, technical blogs, or official docs
- Are directly relevant to the research question

### 5. Filter and Rank Results

Post-retrieval filtering (since `min_likes` isn't available on most tiers):

- **Engagement threshold**: Filter to likes > 10 for signal
- **Timeframe**: Default last 7 days (recent search limit)
- **Deduplication**: Remove retweets and near-duplicate content
- **Spam filtering**: Skip posts with >3 hashtags, crypto cashtags, "giveaway" keywords

### 6. Synthesize into Briefing

Group findings by theme, not by query:

```markdown
### [Theme/Finding Title]

[1-2 sentence summary of the dominant take]

- **@username**: "[key quote or paraphrase]" (NL, NI)
  [Tweet](https://x.com/username/status/id)
- **@username2**: "[another perspective]" (NL, NI)
  [Tweet](https://x.com/username2/status/id2)

Resources shared:
- [Resource title](https://link.com) — [brief description]
```

Include these sections:
- **Key narratives**: 3-5 dominant takes
- **Notable posts**: 5-10 most relevant tweets with links
- **Sentiment summary**: Positive, negative, or mixed
- **Contrarian takes**: Interesting minority opinions (if any)

### 7. Save and Log

Save output to: `~/clawd/drafts/social-research-{topic-slug}-{YYYY-MM-DD}.md`

Include metadata footer:
```markdown
---
## Research Metadata
- **Query**: [original question]
- **Date**: YYYY-MM-DD
- **API calls**: N search (Tier X) + N lookups (Tier Y)
- **Estimated cost**: $X.XX
- **Tweets scanned**: ~N
- **Queries used**: [list actual search strings]
- **Limitations**: [gaps, excluded results, etc.]
```

## Caching Strategy

Cache all API responses with 1-hour TTL:
- Cache key: `{api_tier}:{query_hash}`
- Storage: SQLite at `/host-workspace/cache/social-research.db`
- Log cache hits/misses for cost tracking

## Cost Logging

Log every API call to track spend:
- **Location**: `/host-workspace/logs/social-research-costs.jsonl`
- **Format**: `{"timestamp": "...", "tier": 2, "endpoint": "search", "cost_estimate": 0.015, "query": "..."}`

## Refinement Heuristics

| Problem | Solution |
|---------|----------|
| Too much noise | Add `-RT`, narrow keywords, filter by engagement post-hoc |
| Too few results | Broaden keywords, try synonyms with OR |
| Crypto/spam flooding | Add `-$` to exclude cashtags, `-airdrop -giveaway` |
| Want expert takes | Use `from:` for known voices, or filter `likes > 100` |
| Non-English results | Add `lang:en` |

## Example Usage

Ask the bot:
- "Search X for what devs think about Bun 2.0"
- "What are people saying about the OpenAI outage?"
- "X research: reactions to the new Claude model"
- "Social media research on AI agent frameworks"

## API Reference Files

- `references/twitterapi-io.md` - TwitterAPI.io endpoints
- `references/x-api.md` - Official X API v2 reference
- `references/fxtwitter.md` - FxTwitter free API
