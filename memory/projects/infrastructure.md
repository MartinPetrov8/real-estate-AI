# Infrastructure Project

System configuration, file paths, and gateway settings.

## File Paths

### Voice Messages
- **Location:** `/media/inbound/`
- **Files:** Telegram voice messages (`.ogg` format) are stored here by the gateway
- **Access:** Direct read access for transcription
- **Usage:** When transcribing voice messages, look for files here (not in workspace)

## Quick Reference

| Data Type | Path | Notes |
|-----------|------|-------|
| Voice messages | `/media/inbound/` | Auto-downloaded by Telegram gateway |
| Workspace | `~/clawd/` | My working directory |
| Secrets | `~/.clawd/` | OFF LIMITS - never touch |

---
*Created: 2026-02-10*

## 2026-02-13
- [done] OpenClaw upgraded to 2026.2.13
- [done] QMD disabled (spawn issue), using builtin SQLite memory
- [done] Archive cron set up (30 min)
- [todo] Mac Studio: install OpenClaw + QMD natively, enable QMD backend
- [todo] Mac: run `qmd mcp --http --daemon` for fast queries
- [note] Copy ~/.clawdbot and ~/clawd to Mac, configs transfer directly
