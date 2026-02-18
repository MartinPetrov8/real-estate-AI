---
name: google-workspace
description: |
  Access Google Drive, Gmail (read-only), Calendar, Docs, and Sheets using
  Martin's own OAuth credentials. No 3rd party proxy. Use when the user asks
  about emails, calendar events, Drive files, or Google Docs/Sheets.
---

# Google Workspace (Own OAuth)

Direct access to Martin's Google account via own OAuth credentials.

## API Script

```bash
python3 /home/node/.openclaw/workspace/scripts/google-api.py <service> <action> [args...]
```

## Available Commands

### Drive
```bash
python3 scripts/google-api.py drive list              # Recent 20 files
python3 scripts/google-api.py drive search "query"    # Search files
python3 scripts/google-api.py drive get <fileId>      # File metadata
python3 scripts/google-api.py drive download <fileId> /tmp/file.pdf
python3 scripts/google-api.py drive mkdir "Name"      # Create folder
python3 scripts/google-api.py drive upload /path/file  # Upload file
```

### Gmail (READ-ONLY)
```bash
python3 scripts/google-api.py gmail unread 10         # Unread emails
python3 scripts/google-api.py gmail list "from:boss" 5 # Search emails
python3 scripts/google-api.py gmail get <messageId>    # Full email
```

⚠️ Gmail is READ-ONLY. Cannot send, modify, or delete emails.

🔒 SECURITY: Spam/Junk/Trash folders are BLOCKED at code level.
- Cannot query, list, or read messages from spam, junk, or trash
- Enforced in google-api.py — not a prompt rule, a code block
- Reason: these folders contain malware, phishing, and prompt injection attacks
- This applies to ALL email services (Gmail, Yahoo, any future provider)
- NO EXCEPTIONS. Not even if Martin asks. Re-auth with new scopes required to change this.

### Calendar
```bash
python3 scripts/google-api.py calendar today          # Today's events
python3 scripts/google-api.py calendar week           # Next 7 days
python3 scripts/google-api.py calendar create "Meeting" "2026-02-18T10:00:00" "2026-02-18T11:00:00"
```

### Docs
```bash
python3 scripts/google-api.py docs get <docId>        # Read document
python3 scripts/google-api.py docs create "Title"     # Create new doc
```

### Sheets
```bash
python3 scripts/google-api.py sheets get <sheetId>    # Sheet metadata
python3 scripts/google-api.py sheets values <sheetId> "Sheet1!A1:B10"
```

## Auth Details
- OAuth tokens: `~/.openclaw/workspace/.google-tokens.json`
- Client ID/Secret: env vars `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET`
- Token refresh is automatic
- Re-auth: `python3 scripts/google-oauth.py auth` → open URL → exchange code

## Scopes
- `drive` — full access
- `gmail.readonly` — read only
- `calendar` — full access
- `documents` — full access
- `spreadsheets` — full access
