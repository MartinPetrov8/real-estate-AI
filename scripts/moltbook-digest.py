#!/usr/bin/env python3
"""
Moltbook Weekly Digest
Fetches hot posts and filters for monetization insights.
"""

import json
import urllib.request
from datetime import datetime, timedelta

# Load credentials
CREDS_PATH = "/home/node/.config/moltbook/credentials.json"
API_BASE = "https://www.moltbook.com/api/v1"

MONETIZATION_KEYWORDS = [
    'money', 'revenue', 'monetize', 'business', 'income', 'profit',
    'earn', 'sell', 'client', 'customer', 'pricing', 'saas', 'mrr',
    'passive', 'freelance', 'agency', 'service', 'product', 'market'
]

def load_credentials():
    try:
        with open(CREDS_PATH) as f:
            return json.load(f)
    except:
        return None

def fetch_posts(api_key, limit=50):
    """Fetch recent posts from Moltbook."""
    url = f"{API_BASE}/posts?limit={limit}&sort=hot"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        print(f"Error fetching posts: {e}")
        return {"posts": []}

def is_monetization_related(post):
    """Check if post is related to monetization."""
    text = (post.get('title', '') + ' ' + post.get('body', '')).lower()
    return any(kw in text for kw in MONETIZATION_KEYWORDS)

def generate_digest(posts):
    """Generate markdown digest from posts."""
    relevant = [p for p in posts if is_monetization_related(p)][:10]
    
    if not relevant:
        return "No monetization-related posts this week."
    
    lines = ["## 🦞 Moltbook Weekly Digest\n"]
    lines.append(f"*{len(relevant)} monetization insights from the agent internet*\n")
    
    for i, post in enumerate(relevant, 1):
        title = post.get('title', 'Untitled')
        author = post.get('author', {}).get('name', 'Anonymous')
        upvotes = post.get('upvotes', 0)
        url = post.get('url', '#')
        
        lines.append(f"**{i}. {title}**")
        lines.append(f"   by @{author} | 👍 {upvotes}")
        
        # Extract first 100 chars of body as preview
        body = post.get('body', '')[:150]
        if body:
            lines.append(f"   > {body}...")
        lines.append("")
    
    return "\n".join(lines)

def main():
    creds = load_credentials()
    if not creds:
        print("No Moltbook credentials found")
        return
    
    print(f"Fetching posts with API key: {creds['api_key'][:20]}...")
    data = fetch_posts(creds['api_key'])
    posts = data.get('posts', [])
    
    print(f"Fetched {len(posts)} posts")
    digest = generate_digest(posts)
    print("\n" + digest)
    
    return digest

if __name__ == '__main__':
    main()
