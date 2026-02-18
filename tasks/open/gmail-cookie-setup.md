---
id: gmail-cookie-setup
status: open
priority: high
created: 2026-02-16
owner: martin
project: infrastructure
tags: [gmail, auth, automation]
estimate: 2h
---
# Set Up Gmail Access for Cookie

## Context
Martin has created a Gmail account for Cookie. Need to configure authentication so Cookie can read/send emails.

## Options to Evaluate

### Option 1: OpenClaw Gmail Pub/Sub (Built-in)
- Docs: https://docs.openclaw.ai/automation/gmail-pubsub
- Uses Google Cloud Pub/Sub for real-time email triggers
- Requires: GCP project, OAuth consent screen, Pub/Sub topic
- **Pros:** Native OpenClaw integration, real-time
- **Cons:** GCP setup complexity

### Option 2: Gmail API + OAuth
- Standard Google OAuth2 flow
- Store refresh token securely
- **Pros:** Full Gmail access, well-documented
- **Cons:** Token management, refresh handling

### Option 3: App Password + IMAP
- Simple username/password auth
- **Pros:** Easiest to set up
- **Cons:** Less secure, Google may block, limited features

### Option 4: MCP Gmail Server
- If using Model Context Protocol
- **Pros:** Standardized tool interface
- **Cons:** Newer, less mature

## Recommendation
Start with **Option 1 (Gmail Pub/Sub)** if real-time triggers needed.
Otherwise **Option 2 (OAuth)** for full programmatic access.

## Tasks (Martin)
- [ ] Decide which option fits best
- [ ] Set up GCP project (if Pub/Sub)
- [ ] Configure OAuth credentials
- [ ] Share credentials securely with Cookie
- [ ] Test email read/send

## Security Notes
- Never commit credentials to git
- Use env vars or OpenClaw's auth store
- Limit scopes to minimum needed (gmail.readonly, gmail.send)
