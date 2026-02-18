# X API v2 Reference (Tier 3 - EXPENSIVE)

Use as fallback only when Tier 2 fails.

## Authentication
```
Authorization: Bearer $X_BEARER_TOKEN
```

## Search Endpoint
```
GET https://api.x.com/2/tweets/search/recent?query=QUERY&max_results=100&tweet.fields=created_at,public_metrics,author_id&expansions=author_id&user.fields=username,name&sort_order=relevancy
```

## Search Operators
| Operator | Example |
|----------|---------|
| `from:` | `from:elonmusk` |
| `to:` | `to:elonmusk` |
| `-is:retweet` | Filter retweets |
| `has:links` | Contains links |
| `lang:en` | Language |
| `conversation_id:` | Thread by root ID |

## Rate Limits
- 450 requests per 15-minute window
- Add 350ms delay between requests
