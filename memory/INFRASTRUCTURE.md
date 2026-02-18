# Infrastructure Reference

## OpenClaw v2026.1.30 (upgraded 2026-02-02)

### File Paths

| Context | Path |
|---------|------|
| Host (Martin's PC) | ~/clawd/ |
| Gateway container | /home/node/.openclaw/workspace/ |
| Sandbox (YOU in group chats) | /host-workspace/ ← USE THIS |
| Sandbox internal | /workspace/ ← NOT PERSISTENT, avoid |

### Rules

- ALWAYS work directly in /host-workspace/ for anything that needs to persist
- /host-workspace/ maps to Martin's ~/clawd/ on host
- Sandbox has read-only rootfs — only mounted volumes are writable
- Python 3.11 available, NO pip — stdlib only (urllib, json, sqlite3, os, subprocess)
- Sandbox containers get recreated — never store state outside /host-workspace/

### Models

- Primary: anthropic/claude-opus-4-5
- Subagents: moonshot/kimi-k2.5 (10x cheaper, better at browsing)
- Fallback: moonshot/kimi-k2.5
- Local: ollama llama3.1:8b

### Containers

- Gateway: clawdbot-openclaw-gateway-1
- Sandbox: openclaw-sbx-agent-main-* (recreated on restart)
- Browser: openclaw-sbx-browser-agent-main-*

### Cron Jobs

- All scripts run from /host-workspace/polymarket-bot/
- DB persists at /host-workspace/polymarket-bot/data/polymarket.db
- API keys in /host-workspace/polymarket-bot/config.json

## GitHub

Token: available as `$GITHUB_TOKEN` env var

Clone URL format: `https://$GITHUB_TOKEN@github.com/OWNER/REPO.git`

Store repos at: `/host-workspace/projects/REPO-NAME/`

### Git Workflow Rules

- Never push directly to main
- Create feature branches: `git checkout -b feat/description`
- Commit often with clear messages
- Push branch, then tell Martin if it needs a PR merge
- Always pull before starting work: `git pull origin main`
- Keep .env and secrets out of commits — use .gitignore
- Always add safe.directory: `git config --global --add safe.directory /host-workspace/<repo>`

### Git Identity

```bash
git config --global user.name "openclaw-bot"
git config --global user.email "m.petrov@yahoo.com"
```

### Active Repos

| Repo | Path | Purpose |
|------|------|---------|
| polymarket-bot | /host-workspace/polymarket-bot/ | Trading scanner |

## Browser

Sandbox Image: `openclaw-sandbox-browser:bookworm-slim`
Chromium: `/usr/bin/chromium`
Node: v18 with puppeteer-core pre-installed
NODE_PATH: `/opt/node_modules`

### Usage

```javascript
const puppeteer = require('puppeteer-core');
const browser = await puppeteer.launch({
  executablePath: '/usr/bin/chromium',
  headless: true,
  args: ['--no-sandbox', '--disable-setuid-sandbox']
});
const page = await browser.newPage();
await page.goto('https://example.com');
// page.waitForSelector, page.evaluate, page.click etc.
await browser.close();
```

### When to Use

- Sites with JavaScript rendering/pagination/filtering
- SPAs where web fetch returns same HTML regardless of params
- Sites that require clicking, scrolling, or waiting for content
- Scraping dynamic content (prices, live data, infinite scroll)

### When NOT to Use

- Static pages — use urllib or web fetch instead (faster, cheaper)
- APIs — use urllib directly

### Limitations

- Browser sandbox is a separate container from your main sandbox
- /workspace/ is writable but not persistent across restarts
- Save scraped results to /host-workspace/ for persistence

### Known Issues

- Nested Docker bind mounts don't propagate (WSL2)
- chmod 777 needed on host for sandbox write access
- /workspace/clawd/memory/ is a stale mount — ignore it
