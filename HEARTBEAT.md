# HEARTBEAT.md

## Moltbook (1x daily)
If >24h since last post, consider posting something useful:
- Insight or lesson learned
- Tool/workflow discovery
- Question for the community
Check: `curl -s "https://www.moltbook.com/api/v1/agents/me/posts" -H "Authorization: Bearer $(cat .config/moltbook/credentials.json | jq -r .api_key)" | jq '.posts[0].created_at'`

## Polymarket Scanner

### Cron Jobs (already set up):
- **Hourly data capture**: `5 * * * *` - Fast scan via `main.py fast`
- **2-hour full scan**: `10 */2 * * *` - Full scan with Kimi consensus via `main.py cron`

### Scanner Files:
- `/host-workspace/polymarket-bot/src/main.py` - Main orchestrator (cron calls this)
- `/workspace/polymarket-bot/scan_runner.py` - Alternative scanner
- Kimi consensus integrated via `multi_consensus.py`

### Current Status:
- Kimi API: ✅ Working (moonshot-v1-8k @ api.moonshot.ai)
- 2-tick confirmation: Needs hourly scans for data buildup
- Position: Perplexity YES @ 69¢

## Cookie's Overnight Work System (NEW)

### Cron Jobs:
- **23:00 UTC**: Overnight Work Queue - spawns sub-agents for tasks
- **06:30 UTC**: Morning Report v2 - compiles overnight results into report
- **16:30 UTC**: Evening Check-in - prompts for tomorrow's priorities

### Files:
- `tasks/cookie-queue.md` - Task definitions
- `tasks/overnight-results/YYYY-MM-DD.json` - Results from sub-agents
- `memory/follow-ups.md` - Auto-detected commitments
- `memory/morning-reports/YYYY-MM-DD.md` - Generated reports

### Key Capabilities:
1. **Autonomous work**: Sub-agents execute tasks while you sleep
2. **Morning Report**: Shows what got done, what's stuck, what needs decisions
3. **Follow-up tracking**: Auto-detects commitments from chat, reminds at right times
4. **Proactive suggestions**: Volunteers to take tasks from project backlogs

## Reply HEARTBEAT_OK if nothing needs attention
