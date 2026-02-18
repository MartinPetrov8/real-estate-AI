---
id: openclaw-backup-setup
status: open
priority: medium
created: 2026-02-16
owner: cookie
project: infrastructure
tags: [backup, github, google-drive, cron]
estimate: 2h
---
# Set Up OpenClaw Backup (GitHub + Google Drive)

## Objective
Automated backup system for OpenClaw workspace to prevent data loss.

## Components

### 1. GitHub Backup (Workspace Files)
- [ ] Create private GitHub repo for workspace backup
- [ ] Set up `.gitignore` (exclude credentials, .env, session files, cache)
- [ ] Create hourly cron job for auto-commit + push
- [ ] Export cron definitions to JSON before each commit

**Cron job:**
```
0 * * * * cd ~/.openclaw/workspace && \
  openclaw cron list --json > .cron-backup.json && \
  git add -A && \
  git commit -m "Auto backup $(date +%Y-%m-%d_%H:%M)" && \
  git push
```

**Files to backup:**
- AGENTS.md, SOUL.md, TOOLS.md, USER.md, MEMORY.md
- memory/*.md (daily logs, project files)
- tasks/**/*.md (task queue)
- skills/**/* (custom skills)
- projects/**/* (project files)

**Files to .gitignore:**
```
.env
*.swp
.browsers/
.model-cache/
.trash/
*.db
*.sqlite
credentials.json
*.key
*.pem
```

### 2. Google Drive Backup (Large Files)
- [ ] Install/configure gogcli (OpenClaw's Google CLI tool)
- [ ] Set up daily sync for larger files:
  - SQLite databases
  - Media files (if any)
  - Generated reports/artifacts
- [ ] Create cron job for daily Drive sync

**gogcli setup:**
```bash
# Install gogcli
npm install -g gogcli

# Authenticate
gog auth login

# Sync command (daily cron)
gog drive upload ~/.openclaw/workspace/data/ --folder "OpenClaw Backups"
```

### 3. Verification
- [ ] Test restore from GitHub backup
- [ ] Test restore from Google Drive
- [ ] Document recovery procedure

## References
- ClawSync: https://github.com/waynesutton/clawsync
- gogcli: https://gogcli.sh/
- OpenClaw docs: https://docs.openclaw.ai

## Notes
- Based on X research (2026-02-16): most users do hourly GitHub + daily Google Drive
- Consider: Obsidian sync as optional layer for visual management
