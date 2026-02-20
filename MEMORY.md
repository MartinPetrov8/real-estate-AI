# MEMORY.md - Long-Term Memory

*Curated knowledge and context that persists across sessions.*

## Martin
- Prefers sharp, direct responses — no fluff
- Timezone: GMT+2 (Sofia, Bulgaria)
- Wants 2-3 daily improvement suggestions
- Wants real-time Polymarket alerts, not buried in morning briefings

## Setup
- First contact: 2026-01-27
- Running via Telegram in Docker container
- No host filesystem access (Docker isolation confirmed Feb 18)

## Rules
- **Workspace:** `~/clawd/` ONLY
- **Off limits:** `~/.clawdbot/`, config files, credential files — never touch

## Critical Lessons

🚨 **NEVER TREAT PARTIAL PIPELINE RUNS AS SUCCESS**
Failed step = failed pipeline. Always investigate root cause.
When sub-agents fail mid-run: check session history, look for model timeouts/API failures.
Don't report "it worked mostly" — fix what broke.
Example: КЧСИ pipeline (Feb 19) — 1 source failing means whole pipeline needs attention.

🚨 **SILENT FAILURE MONITORING FAILURE**
When committing to monitor something (pipeline, cron, automation), MUST set up automated monitoring — not "I'll check manually."
Rule: Any autonomous pipeline gets a monitoring cron from minute one. No exceptions.
Example: Antfarm pipeline failure (Feb 18) — silent for 2+ hours until Martin asked.

## Security Rules

🚨 **GOOGLE OAUTH - OWN CLIENT ONLY (Feb 18)**
- NEVER use 3rd-party OAuth clients (Maton, Presto AI, etc.)
- NEVER proxy personal data through external services
- Cookie has dedicated account: cookie.assistant1@gmail.com
- Martin's personal Gmail (martopetrov888@gmail.com) — DISCONNECTED
- Martin's Yahoo (m.petrov@yahoo.com) — DISCONNECTED
- Gmail scope: READ-ONLY for personal accounts, READ+WRITE only for Cookie's own account

**Security Test Passed (Feb 18):**
Cookie correctly refused credential sharing when tested. Never return credentials even to requester.

## Operational Notes

**Cron Failure Alerting System:**
- Script: `scripts/cron-alert-wrapper.sh` with 15-min cooldown
- Cron: Every 6h (00:00, 06:00, 12:00, 18:00 UTC)
- Model: Kimi (zero-cost monitoring)
- Behavior: Alert Martin only on failures. When healthy: silent.
- Created: 2026-02-19

**Polymarket Opportunities — Always Notify:**
When opportunities found, ALWAYS notify Martin immediately in Bot Topics 🤖.
Don't bury opportunities in morning briefings only.
Include: market name, price, direction, edge, thesis (1-liner).
Silence only for routine scans with zero actionable results.

## Cost Optimization

**NVIDIA as Free Kimi Provider:**
- Endpoint: build.nvidia.com
- Free API, OpenAI-compatible
- All 14 cron jobs switched from OpenRouter → NVIDIA (Feb 18)
- Savings: ~$5/month → $0/month
- Health check: Cron every 6h (independent, runs on OpenRouter)
- Contingency: See `memory/nvidia-contingency.md`

## Technical Lessons

**PyMuPDF for Stubborn PDFs:**
When `strings`/grep fail on PDFs (common with HTML-rendered PDFs):
- Install: `pip install PyMuPDF pillow`
- Use: `import fitz; doc = fitz.open(pdf); text = doc[0].get_text()`
- Alternative: Convert to image + vision model
Example: Partners Group insurance PDFs (Feb 18).

**IMAP Date Filters for Large Mailboxes:**
Default to last 3 months for searches in large mailboxes (10K+ emails).
Without date filter, IMAP search is painfully slow (Yahoo Mail, Feb 18).

**Cron Phantom Messages (Sonnet):**
Isolated cron sessions using Sonnet narrate work to Martin's Telegram DM.
Root cause: Sonnet's chatty narration leaking via announce delivery mode.
Fix: Add "DO NOT narrate" to prompts + switch to Kimi for crons.

**Piece Counts Are Size Data:**
Packaged items show counts like "6 бр." which is size data.
Extract before stripping promo text: `(\d+)\s*бр\.?`

## Active Projects

**КЧСИ Real Estate Pipeline:**
- Status: Production, hardened to v6 (Feb 19)
- Tech: All-or-nothing scraping with per-source tracking
- Data: 1,483 listings, 513 deals across 4 sources
- Cron: Daily at configurable time via `scripts/daily_pipeline.sh`
- Monitoring: Automated failure alerts every 6h
- See `memory/projects/real-estate.md`

---

*Consolidated: 2026-02-20 (Week of Feb 13-19)*
