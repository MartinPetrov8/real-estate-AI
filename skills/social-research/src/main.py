#!/usr/bin/env python3
"""
Social Media Research Tool - Cost-Optimized X/Twitter Research

Tiered API strategy:
- Tier 1 (Free): FxTwitter - single tweet lookups
- Tier 2 (Cheap): TwitterAPI.io - search, profiles ($0.15/1K tweets)
- Tier 3 (Expensive): Official X API - fallback ($3-10/1K tweets)
"""

import os
import sys
import json
import sqlite3
import hashlib
import argparse
from datetime import datetime, timedelta
from urllib.request import Request, urlopen
from urllib.parse import quote_plus, urlencode
from urllib.error import HTTPError, URLError
from pathlib import Path

# Configuration
CACHE_TTL_HOURS = 1
CACHE_DB = Path("/host-workspace/cache/social-research.db")
COST_LOG = Path("/host-workspace/logs/social-research-costs.jsonl")
OUTPUT_DIR = Path("/host-workspace/drafts")

# API Keys from environment
TWITTERAPI_IO_KEY = os.environ.get("TWITTERAPI_IO_KEY", "")
X_BEARER_TOKEN = os.environ.get("X_BEARER_TOKEN", "")

# Cost estimates per request
COSTS = {
    "tier1": 0.0,          # FxTwitter is free
    "tier2": 0.00015,      # TwitterAPI.io ~$0.15/1K
    "tier3": 0.01,         # X API ~$10/1K
}


def init_cache():
    """Initialize SQLite cache database."""
    CACHE_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(CACHE_DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cache (
            key TEXT PRIMARY KEY,
            value TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    return conn


def get_cached(conn, key: str) -> dict | None:
    """Get cached response if not expired."""
    cursor = conn.execute(
        "SELECT value, created_at FROM cache WHERE key = ?", (key,)
    )
    row = cursor.fetchone()
    if row:
        created = datetime.fromisoformat(row[1])
        if datetime.now() - created < timedelta(hours=CACHE_TTL_HOURS):
            return json.loads(row[0])
    return None


def set_cached(conn, key: str, value: dict):
    """Store response in cache."""
    conn.execute(
        "INSERT OR REPLACE INTO cache (key, value, created_at) VALUES (?, ?, ?)",
        (key, json.dumps(value), datetime.now().isoformat())
    )
    conn.commit()


def log_cost(tier: str, endpoint: str, query: str, cost: float):
    """Log API call for cost tracking."""
    COST_LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(),
        "tier": tier,
        "endpoint": endpoint,
        "query": query[:100],
        "cost_estimate": cost
    }
    with open(COST_LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")


def http_get(url: str, headers: dict = None) -> dict:
    """Make HTTP GET request and return JSON."""
    req = Request(url, headers=headers or {})
    req.add_header("User-Agent", "SocialResearchBot/1.0")
    try:
        with urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except HTTPError as e:
        return {"error": True, "status": e.code, "message": str(e)}
    except URLError as e:
        return {"error": True, "status": 0, "message": str(e)}
    except json.JSONDecodeError:
        return {"error": True, "status": 0, "message": "Invalid JSON response"}


# =============================================================================
# Tier 1: FxTwitter (Free) - Single tweet lookups only
# =============================================================================

def fxtwitter_get_tweet(tweet_id: str) -> dict:
    """Fetch single tweet via FxTwitter (free)."""
    url = f"https://api.fxtwitter.com/i/status/{tweet_id}"
    result = http_get(url)
    log_cost("tier1", "tweet_lookup", tweet_id, COSTS["tier1"])
    return result


# =============================================================================
# Tier 2: TwitterAPI.io (Cheap) - Search, profiles, timelines
# =============================================================================

def twitterapi_search(query: str, query_type: str = "Latest", cursor: str = None) -> dict:
    """Search tweets via TwitterAPI.io."""
    if not TWITTERAPI_IO_KEY:
        return {"error": True, "message": "TWITTERAPI_IO_KEY not set"}
    
    params = {"query": query, "queryType": query_type}
    if cursor:
        params["cursor"] = cursor
    
    url = f"https://api.twitterapi.io/twitter/tweet/advanced_search?{urlencode(params)}"
    headers = {"X-API-Key": TWITTERAPI_IO_KEY}
    
    result = http_get(url, headers)
    log_cost("tier2", "search", query, COSTS["tier2"])
    return result


def twitterapi_user_tweets(username: str) -> dict:
    """Get user's recent tweets via TwitterAPI.io."""
    if not TWITTERAPI_IO_KEY:
        return {"error": True, "message": "TWITTERAPI_IO_KEY not set"}
    
    url = f"https://api.twitterapi.io/twitter/user/last_tweets?userName={username}"
    headers = {"X-API-Key": TWITTERAPI_IO_KEY}
    
    result = http_get(url, headers)
    log_cost("tier2", "user_tweets", username, COSTS["tier2"])
    return result


def twitterapi_user_info(username: str) -> dict:
    """Get user profile via TwitterAPI.io."""
    if not TWITTERAPI_IO_KEY:
        return {"error": True, "message": "TWITTERAPI_IO_KEY not set"}
    
    url = f"https://api.twitterapi.io/twitter/user/info?userName={username}"
    headers = {"X-API-Key": TWITTERAPI_IO_KEY}
    
    result = http_get(url, headers)
    log_cost("tier2", "user_info", username, COSTS["tier2"])
    return result


# =============================================================================
# Tier 3: Official X API (Expensive) - Fallback
# =============================================================================

def xapi_search(query: str, max_results: int = 100) -> dict:
    """Search tweets via official X API v2."""
    if not X_BEARER_TOKEN:
        return {"error": True, "message": "X_BEARER_TOKEN not set"}
    
    params = {
        "query": query,
        "max_results": max_results,
        "tweet.fields": "created_at,public_metrics,author_id,conversation_id,entities",
        "expansions": "author_id",
        "user.fields": "username,name,public_metrics",
        "sort_order": "relevancy"
    }
    
    url = f"https://api.x.com/2/tweets/search/recent?{urlencode(params)}"
    headers = {"Authorization": f"Bearer {X_BEARER_TOKEN}"}
    
    result = http_get(url, headers)
    log_cost("tier3", "search", query, COSTS["tier3"])
    return result


# =============================================================================
# High-level research functions
# =============================================================================

def search_with_fallback(query: str, cache_conn) -> tuple[list, str]:
    """
    Search using tiered approach: Tier 2 first, then Tier 3 fallback.
    Returns (tweets_list, tier_used)
    """
    cache_key = f"search:{hashlib.md5(query.encode()).hexdigest()}"
    
    # Check cache first
    cached = get_cached(cache_conn, cache_key)
    if cached:
        print(f"[CACHE HIT] {query[:50]}...", file=sys.stderr)
        return cached.get("tweets", []), "cache"
    
    # Try Tier 2 (TwitterAPI.io)
    print(f"[TIER 2] Searching: {query[:50]}...", file=sys.stderr)
    result = twitterapi_search(query)
    
    if not result.get("error"):
        tweets = result.get("tweets", [])
        set_cached(cache_conn, cache_key, {"tweets": tweets})
        return tweets, "tier2"
    
    # Fallback to Tier 3 (X API)
    print(f"[TIER 3 FALLBACK] Tier 2 failed, trying X API...", file=sys.stderr)
    result = xapi_search(query)
    
    if not result.get("error"):
        # Normalize X API response to match Tier 2 format
        tweets = normalize_xapi_response(result)
        set_cached(cache_conn, cache_key, {"tweets": tweets})
        return tweets, "tier3"
    
    print(f"[ERROR] All tiers failed: {result.get('message')}", file=sys.stderr)
    return [], "failed"


def normalize_xapi_response(result: dict) -> list:
    """Convert X API v2 response to simplified tweet format."""
    tweets = []
    users = {u["id"]: u for u in result.get("includes", {}).get("users", [])}
    
    for t in result.get("data", []):
        user = users.get(t.get("author_id"), {})
        tweets.append({
            "id": t.get("id"),
            "text": t.get("text"),
            "author": {
                "userName": user.get("username"),
                "name": user.get("name")
            },
            "createdAt": t.get("created_at"),
            "legacy": {
                "favorite_count": t.get("public_metrics", {}).get("like_count", 0),
                "retweet_count": t.get("public_metrics", {}).get("retweet_count", 0),
                "reply_count": t.get("public_metrics", {}).get("reply_count", 0)
            }
        })
    return tweets


def decompose_query(question: str) -> list[str]:
    """
    Break research question into multiple search queries covering different angles.
    Returns 2-4 targeted queries.
    """
    # Extract key topic (simplified - in practice, use LLM for better decomposition)
    topic = question.lower()
    for prefix in ["what are people saying about", "search x for", "x research", 
                   "twitter research", "check twitter for", "what's twitter saying about"]:
        topic = topic.replace(prefix, "").strip()
    
    # Remove punctuation
    topic = topic.strip("?!.,")
    
    queries = [
        f"{topic} lang:en -is:retweet",                    # Core + filter
        f"{topic} (love OR great OR awesome) lang:en",     # Positive sentiment
        f"{topic} (broken OR bug OR issue) lang:en",       # Pain points
        f"{topic} has:links lang:en",                      # Posts with resources
    ]
    
    return queries[:4]


def format_tweet(tweet: dict) -> str:
    """Format a single tweet for output."""
    author = tweet.get("author", {})
    username = author.get("userName", "unknown")
    legacy = tweet.get("legacy", {})
    likes = legacy.get("favorite_count", 0)
    retweets = legacy.get("retweet_count", 0)
    text = tweet.get("text", "")[:280]
    tweet_id = tweet.get("id", "")
    
    return f"""- **@{username}**: "{text}" ({likes}L, {retweets}RT)
  [Tweet](https://x.com/{username}/status/{tweet_id})"""


def research(question: str, output_markdown: bool = True) -> str:
    """
    Main research function. Decomposes question, searches all angles,
    and synthesizes results.
    """
    cache_conn = init_cache()
    
    print(f"\n{'='*60}", file=sys.stderr)
    print(f"RESEARCHING: {question}", file=sys.stderr)
    print(f"{'='*60}\n", file=sys.stderr)
    
    # Decompose into queries
    queries = decompose_query(question)
    print(f"Decomposed into {len(queries)} queries:", file=sys.stderr)
    for q in queries:
        print(f"  - {q}", file=sys.stderr)
    print(file=sys.stderr)
    
    # Search each query
    all_tweets = []
    tier_usage = {"tier2": 0, "tier3": 0, "cache": 0, "failed": 0}
    
    for query in queries:
        tweets, tier = search_with_fallback(query, cache_conn)
        tier_usage[tier] = tier_usage.get(tier, 0) + 1
        all_tweets.extend(tweets)
    
    # Deduplicate by tweet ID
    seen_ids = set()
    unique_tweets = []
    for t in all_tweets:
        tid = t.get("id")
        if tid and tid not in seen_ids:
            seen_ids.add(tid)
            unique_tweets.append(t)
    
    # Sort by engagement
    unique_tweets.sort(
        key=lambda t: t.get("legacy", {}).get("favorite_count", 0),
        reverse=True
    )
    
    # Filter to top 20 highest engagement
    top_tweets = unique_tweets[:20]
    
    # Calculate estimated cost
    cost = (tier_usage.get("tier2", 0) * COSTS["tier2"] + 
            tier_usage.get("tier3", 0) * COSTS["tier3"])
    
    # Generate output
    if output_markdown:
        output = generate_markdown_report(question, top_tweets, queries, tier_usage, cost)
    else:
        output = json.dumps({"tweets": top_tweets, "meta": tier_usage}, indent=2)
    
    # Save to file
    slug = "".join(c if c.isalnum() else "-" for c in question[:30].lower())
    date = datetime.now().strftime("%Y-%m-%d")
    output_file = OUTPUT_DIR / f"social-research-{slug}-{date}.md"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file.write_text(output)
    print(f"\nSaved to: {output_file}", file=sys.stderr)
    
    return output


def generate_markdown_report(question: str, tweets: list, queries: list, 
                              tier_usage: dict, cost: float) -> str:
    """Generate markdown research report."""
    date = datetime.now().strftime("%Y-%m-%d")
    
    # Group tweets (simplified - just list them by engagement)
    report = f"""# Social Media Research: {question}

**Date**: {date}

## Key Findings

"""
    
    if not tweets:
        report += "*No relevant tweets found.*\n\n"
    else:
        # Top 10 notable posts
        report += "### Notable Posts\n\n"
        for tweet in tweets[:10]:
            report += format_tweet(tweet) + "\n\n"
        
        # Quick stats
        total_likes = sum(t.get("legacy", {}).get("favorite_count", 0) for t in tweets)
        report += f"\n### Summary Stats\n\n"
        report += f"- **Tweets analyzed**: {len(tweets)}\n"
        report += f"- **Total engagement**: {total_likes:,} likes\n"
        report += f"- **Top tweet likes**: {tweets[0].get('legacy', {}).get('favorite_count', 0):,}\n"
    
    # Metadata
    report += f"""
---

## Research Metadata

- **Query**: {question}
- **Date**: {date}
- **API calls**: {tier_usage.get('tier2', 0)} Tier 2, {tier_usage.get('tier3', 0)} Tier 3, {tier_usage.get('cache', 0)} cached
- **Estimated cost**: ${cost:.4f}
- **Queries used**:
"""
    for q in queries:
        report += f"  - `{q}`\n"
    
    report += f"\n*Generated by social-research skill*\n"
    
    return report


# =============================================================================
# CLI
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Social Media Research Tool")
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search X/Twitter")
    search_parser.add_argument("query", help="Research question")
    search_parser.add_argument("--markdown", "-m", action="store_true", 
                               help="Output as markdown (default)")
    search_parser.add_argument("--json", "-j", action="store_true",
                               help="Output as JSON")
    
    # Tweet lookup command
    tweet_parser = subparsers.add_parser("tweet", help="Get single tweet")
    tweet_parser.add_argument("tweet_id", help="Tweet ID")
    
    # User command
    user_parser = subparsers.add_parser("user", help="Get user info/tweets")
    user_parser.add_argument("username", help="Twitter username")
    user_parser.add_argument("--tweets", "-t", action="store_true",
                            help="Get user's recent tweets")
    
    # Cost report command
    cost_parser = subparsers.add_parser("costs", help="Show cost summary")
    
    args = parser.parse_args()
    
    if args.command == "search":
        output = research(args.query, output_markdown=not args.json)
        print(output)
    
    elif args.command == "tweet":
        result = fxtwitter_get_tweet(args.tweet_id)
        print(json.dumps(result, indent=2))
    
    elif args.command == "user":
        if args.tweets:
            result = twitterapi_user_tweets(args.username)
        else:
            result = twitterapi_user_info(args.username)
        print(json.dumps(result, indent=2))
    
    elif args.command == "costs":
        if COST_LOG.exists():
            total = 0
            tier_totals = {}
            with open(COST_LOG) as f:
                for line in f:
                    entry = json.loads(line)
                    cost = entry.get("cost_estimate", 0)
                    tier = entry.get("tier", "unknown")
                    total += cost
                    tier_totals[tier] = tier_totals.get(tier, 0) + cost
            
            print(f"Total estimated cost: ${total:.4f}")
            for tier, cost in sorted(tier_totals.items()):
                print(f"  {tier}: ${cost:.4f}")
        else:
            print("No cost data yet.")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
