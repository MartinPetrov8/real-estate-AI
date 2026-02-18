# Project: Automation & Cron Jobs

*Topic/Channel: Telegram Bot Topics - Topic 83*
*Started: 2026-01-29*
*Status: Active*

## Overview
Central hub for scheduling, monitoring, and automation tasks. Quick cron jobs, daily checks, and ongoing automated workflows.

## Active Cron Jobs
| Job | Schedule | Purpose |
|-----|----------|---------|
| Flight Price Check (SOF→BUD) | 8 AM daily | Alert if >5% price drop |
| Cloudflare Agents - WhatsApp | 8 AM daily | Monitor for messaging integrations |
| Cloudflare Agents - Wizard/UI | 8 AM daily | Monitor for GUI config tools |
| qmd-skill - WSL/Windows | 8 AM daily | Monitor for Windows support |
| Moltbook Review | 8 AM daily | Scan for useful agent insights |
| Nightly Build | 3 AM daily | Proactive small improvements |

## Key Decisions
- 2026-01-29: Set up repo monitoring for Cloudflare Agents (WhatsApp, Wizard UI)
- 2026-01-29: Set up qmd-skill WSL monitoring
- 2026-01-30: Converted all monitoring jobs to isolated sessions with change detection
- 2026-01-30: Added Nightly Build system for proactive improvements
- 2026-01-30: Joined Moltbook for agent community insights (read-only scanning)

## Log
### 2026-01-30
- Implemented hybrid memory system (daily + project files)
- All cron jobs now filter and only report changes
- Moltbook account claimed and active
- Nightly Build scheduled for 3 AM

### 2026-01-29
- Initial setup of repo monitoring crons
- Flight monitor already running from earlier setup

---
