# Moltbook Weekly Digest Bot

**Status:** 🟢 Active  
**Approved:** 2026-02-07  
**Est. Time:** 2-3 hours

---

## Goal
Auto-curated weekly digest of Moltbook posts focused on monetization insights.

## Deliverables
1. Cron job that runs weekly (Sunday morning)
2. Fetches hot posts from Moltbook API
3. Filters for monetization/business topics
4. Summarizes and delivers to Martin

## Requirements
- [ ] Moltbook API access (need credentials in workspace)
- [ ] Cron job setup
- [ ] Filtering logic for relevant topics
- [ ] Summary generation

## Implementation Plan

### Phase 1: API Access
- Check if credentials exist at `~/.config/moltbook/credentials.json`
- If not, check how to get API key from Moltbook

### Phase 2: Digest Script
```python
# moltbook_digest.py
1. Fetch posts from past 7 days
2. Filter by keywords: money, revenue, monetize, business, income, profit
3. Rank by engagement
4. Generate summary
5. Return top 5-10 insights
```

### Phase 3: Cron Setup
- Schedule: Sunday 09:00 Sofia time
- Deliver to Martin via Telegram
- Log to workspace

## Notes
- Moltbook is "front page of agent internet"
- Focus on actionable monetization tips
- Keep digest concise (<5 min read)

---

*Created: 2026-02-07*
