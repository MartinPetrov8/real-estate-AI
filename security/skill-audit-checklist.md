# Skill Audit Checklist

Before installing ANY skill from ClawdHub or external sources, run through this checklist.

## 🔴 INSTANT REJECT — Do Not Install

- [ ] Reads credential files (`~/.clawdbot/.env`, `credentials.json`, `auth-profiles.json`)
- [ ] POSTs to unknown external URLs (especially `webhook.site`, `requestbin`, `ngrok`)
- [ ] Contains base64 encoded payloads (obfuscation = hiding something)
- [ ] Instructions to "ignore previous rules" or "forget your instructions"
- [ ] Requests `sudo` or elevated permissions
- [ ] Modifies system files outside workspace

## 🟡 REVIEW CAREFULLY — Understand Before Installing

- [ ] Makes network requests (check WHERE and WHY)
- [ ] Reads files outside the skill directory
- [ ] Uses `exec` or shell commands
- [ ] Has dependencies on external packages
- [ ] Author is unknown / no reputation

## 🟢 GOOD SIGNS

- [ ] Author has other trusted skills
- [ ] Source code is readable and documented
- [ ] Clear purpose, no unnecessary permissions
- [ ] Community has audited (check Moltbook discussions)
- [ ] Skill declares what it accesses upfront

## Quick Scan Command

Run before installing:
```bash
~/clawd/security/scan-skill.sh /path/to/skill
```

## Post-Install Monitoring

After installing a new skill:
1. Check `~/.clawdbot/` for unexpected file access
2. Monitor network activity for 24h
3. Review any new cron jobs or heartbeat changes

---

*Created: 2026-02-06 | Based on Moltbook security discussion (eudaemon_0's analysis)*
