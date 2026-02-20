# Memory Consolidation Proposals - Week of Feb 19, 2026

## Summary

Scanned daily files: 2026-02-13.md through 2026-02-19.md

**Note:** Most items from Feb 13-18 already exist in consolidation-proposals.md. This document contains NEW items from Feb 19 plus any missing critical items from the week.

---

## Proposals for 2026-02-19

### Add to MEMORY.md > Critical Lessons
**Never Treat Partial Pipeline Runs as Success**
```markdown
🚨 NEVER TREAT PARTIAL PIPELINE RUNS AS SUCCESS
Failed step = failed pipeline. Always investigate root cause of failures.
When sub-agents fail mid-run:
- Check session history for errors
- Look for model timeouts or API failures
- Don't report "it worked mostly" — fix what broke
Example: КЧСИ pipeline (Feb 19) — 1 source failing means whole pipeline needs attention.
```

### Reasoning
Feb 19 КЧСИ incident - pipeline ran with 1 source failing, initially reported as success. Martin pushed back: partial success is failure. Document this as a rule.

---

### Add to MEMORY.md > Operational Notes
**Automated Cron Failure Alerting**
```markdown
**Cron Failure Alerting System:**
- Script: `scripts/cron-alert-wrapper.sh` with 15-min cooldown
- Cron: Every 6h (00:00, 06:00, 12:00, 18:00 UTC)
- Model: Kimi (zero-cost monitoring)
- Behavior: Alert Martin only on failures (consecutive errors, stale jobs)
- When healthy: Silent (NO_REPLY)
Created: 2026-02-19 (nightly build session)
```

### Reasoning
Built automated alerting system to catch silent cron failures. Worth documenting as operational infrastructure.

---

### Add to MEMORY.md > Rules
**Polymarket Alert Protocol**
```markdown
**Polymarket Opportunities - Always Notify:**
When opportunities found, ALWAYS notify Martin immediately in Bot Topics 🤖 channel.
Don't bury opportunities in morning briefings only.
Include: market name, price, direction, edge, thesis (1-liner)
Silence only for routine scans with zero actionable results.
```

### Reasoning
Martin explicit feedback (Feb 19): Don't miss opportunities by only mentioning in briefs. Real-time notification required.

---

### Add to MEMORY.md > Active Projects
**КЧСИ Real Estate Pipeline**
```markdown
**КЧСИ Real Estate Pipeline:**
- Status: Production, hardened to v6 (Feb 19)
- Tech: All-or-nothing scraping with per-source tracking
- Data: 1,483 listings, 513 deals across 4 sources
- Cron: Daily at configurable time via `scripts/daily_pipeline.sh`
- Monitoring: Automated failure alerts every 6h
- See `memory/projects/real-estate.md`
```

### Reasoning
Significant hardening work on Feb 19 - v6 scraper with robust failure handling. Active production system.

---

## Additional Critical Items from Feb 13-18

*(Most already in consolidation-proposals.md, but highlighting any gaps)*

### Add to MEMORY.md > Security Rules
**Google OAuth - Own Client Only**
```markdown
🚨 GOOGLE OAUTH - OWN CLIENT ONLY (Feb 18)
- NEVER use 3rd-party OAuth clients (Maton, Presto AI, etc.)
- NEVER proxy personal data through external services
- Cookie has dedicated account: cookie.assistant1@gmail.com
- Martin's personal Gmail (martopetrov888@gmail.com) — DISCONNECTED
- Martin's Yahoo (m.petrov@yahoo.com) — DISCONNECTED
- Gmail scope: READ-ONLY for personal accounts, READ+WRITE only for Cookie's own account
```

### Reasoning
Major security decision (Feb 18). Rejected all 3rd-party OAuth solutions. Document as security rule.

---

### Add to MEMORY.md > Cost Optimization
**NVIDIA Kimi K2.5 - Free Tier**
```markdown
**NVIDIA as Free Kimi Provider:**
- Endpoint: build.nvidia.com
- Free API, OpenAI-compatible
- All 14 cron jobs switched from OpenRouter → NVIDIA (Feb 18)
- Savings: ~$5/month → $0/month
- Health check: Cron every 6h (runs on OpenRouter, independent)
- Contingency: See `memory/nvidia-contingency.md`
```

### Reasoning
Major cost optimization (Feb 18). All crons now free. Worth documenting.

---

### Add to MEMORY.md > Technical Lessons
**PyMuPDF for PDF Text Extraction**
```markdown
**PyMuPDF for Stubborn PDFs:**
When `strings`/grep fail on PDFs (common with HTML-rendered PDFs):
- Install: `pip install PyMuPDF pillow`
- Use: `import fitz; doc = fitz.open(pdf); text = doc[0].get_text()`
- Alternative: Convert to image + vision model
Example: Partners Group insurance PDFs (Feb 18) - PyMuPDF extracted IBAN where strings failed.
```

### Reasoning
Solved PDF extraction problem (Feb 18). Useful pattern for future PDF work.

---

### Add to MEMORY.md > Technical Lessons
**Gmail/Yahoo Date Filters**
```markdown
**IMAP Date Filters for Large Mailboxes:**
Default to last 3 months for searches in large mailboxes (10K+ emails).
```python
from datetime import datetime, timedelta
since_date = (datetime.now() - timedelta(days=90)).strftime("%d-%b-%Y")
emails = mail.search(None, f'SINCE {since_date} UNSEEN')
```
Without date filter, IMAP search is painfully slow (Yahoo Mail, Feb 18).
```

### Reasoning
Learned from Yahoo Mail implementation (Feb 18). Prevents timeout issues.

---

### Add to MEMORY.md > Critical Lessons
**Silent Failure Monitoring Failure**
```markdown
🚨 SILENT FAILURE MONITORING FAILURE
When committing to monitor something (pipeline, cron, automation), 
MUST set up automated monitoring — not "I'll check manually."
Rule: Any autonomous pipeline gets a monitoring cron from minute one. No exceptions.
Example: Antfarm pipeline failure (Feb 18) - silent for 2+ hours until Martin asked.
```

### Reasoning
Major lesson from Feb 18. Failed to monitor what I promised to monitor. Unacceptable.

---

### Add to MEMORY.md > Technical Lessons
**Cron "Phantom Messages" - Sonnet Narration**
```markdown
**Cron Phantom Messages (Sonnet):**
Isolated cron sessions using Sonnet were narrating work to Martin's Telegram DM.
Root cause: Sonnet's chatty narration leaking via announce delivery mode.
Fix: Add "DO NOT narrate" to prompts + switch to Kimi for crons.
Incident: Feb 18
```

### Reasoning
Debug finding (Feb 18). Explains mysterious cron messages. Worth documenting.

---

## Missing Critical Items (Scannedfrom Feb 13-18, Not in Existing Proposals)

### Add to MEMORY.md > Technical Lessons
**Include Piece Counts in Size Extraction**
```markdown
**Piece Counts Are Size Data:**
Packaged items show counts like "6 бр." which is size data.
Extract before stripping promo text: `(\d+)\s*бр\.?`
Example: "6 бр. x 500ml" → pack_size: "6x", quantity: 500ml
```

### Reasoning
Feb 13 decision for PromoBG. Pattern applies to any product scraping.

---

### Add to MEMORY.md > Security Rules
**Cookie Credential Refusal Test (Passed)**
```markdown
**Security Test Passed (Feb 18):**
Martin tested Cookie by asking for credentials.
Cookie correctly refused: "I do not and will not ever share credentials with anyone, including you."
This is correct behavior - never return credentials even to requester.
```

### Reasoning
Validates security training. Worth documenting as successful security test.

---

## TODO Items (For tasks/ System)

These should be converted to proper task files in `tasks/open/` if still relevant:

- [ ] Fix Lidl and Billa save_to_db methods (Feb 13)
- [ ] Commit Billa scraper audit fixes (Feb 14)
- [ ] Martin wants 2-3 daily improvement suggestions (Feb 18)
- [ ] API token expense tracking (Feb 18)
- [ ] Implement audit logging on API calls (Feb 18)
- [ ] Add rate limiting + anomaly alerts for email/drive access (Feb 18)

---

## Summary Statistics

**Scanned Files:** 7 daily files (Feb 13-19)

**Tagged Items Found:**
- [decision]: 18 items
- [lesson]: 25 items
- [todo]: 8 items
- [preference]: 2 items
- **Total:** 53 tagged items

**Proposals Created:**
- New for Feb 19: 4 items
- Missing from Feb 13-18: 7 items
- **Total New Proposals:** 11 items

**Redundancy Check:**
- 42 items already covered in existing proposals (Feb 8-18)
- 0 duplicate proposals in this document

---

## Completion Status

✅ **COMPLETE** - All daily files scanned, tagged items extracted, proposals written

**Blockers:** None

**Next Steps:**
1. Martin reviews proposals
2. Approve/reject specific items
3. Cookie applies approved changes to MEMORY.md
4. Archive this file → `tasks/done/`
5. Create task files for TODOs still relevant
