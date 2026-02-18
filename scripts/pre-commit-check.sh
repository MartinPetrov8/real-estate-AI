#!/bin/bash
# ── Pre-commit Sensitive Data Check ──
# Scans staged files for credentials, tokens, cookies, and secrets.
# Exit 0 = clean, Exit 1 = sensitive data found.
set -euo pipefail

WORKSPACE_DIR="/home/node/.openclaw/workspace"
cd "$WORKSPACE_DIR" || exit 1

FOUND=0

# ── 1. Check for files that should NEVER be committed ──
BANNED_FILES=(
    ".google-tokens.json"
    "credentials.json"
    ".env"
    "*.pem"
    "*.key"
    "*.p12"
    "*.pfx"
    "cookie-store"
    "cookies.sqlite"
    "Cookies"
    "session_token"
    ".netrc"
)

for pattern in "${BANNED_FILES[@]}"; do
    MATCHES=$(git diff --cached --name-only 2>/dev/null | grep -i "$pattern" || true)
    if [ -n "$MATCHES" ]; then
        echo "🔒 BANNED FILE: $MATCHES"
        FOUND=1
    fi
done

# ── 2. Scan staged content for secret patterns ──
PATTERNS=(
    # API keys and tokens
    'AIza[0-9A-Za-z_-]{35}'                    # Google API key
    'ya29\.[0-9A-Za-z_-]+'                     # Google OAuth token
    'ghp_[0-9A-Za-z]{36}'                      # GitHub PAT (classic)
    'github_pat_[0-9A-Za-z_]{82}'              # GitHub PAT (fine-grained)
    'sk-[0-9A-Za-z]{48}'                       # OpenAI API key
    'sk-ant-[0-9A-Za-z_-]{90,}'               # Anthropic API key
    'xoxb-[0-9]{10,13}-[0-9A-Za-z]+'          # Slack bot token
    'xoxp-[0-9]{10,13}-[0-9A-Za-z]+'          # Slack user token
    
    # AWS
    'AKIA[0-9A-Z]{16}'                         # AWS access key
    
    # Private keys
    '-----BEGIN (RSA |EC |DSA )?PRIVATE KEY-----'
    '-----BEGIN OPENSSH PRIVATE KEY-----'
    
    # Browser session data
    'chrome-extension://'
    'moz-extension://'
    'session_id.*=[0-9a-f]{32,}'
    'connect\.sid.*=s%3A'
    
    # Generic secrets
    'password["\x27]?\s*[:=]\s*["\x27][^"\x27]{8,}'
    'secret["\x27]?\s*[:=]\s*["\x27][^"\x27]{8,}'
    'app_password["\x27]?\s*[:=]\s*["\x27]'
    
    # Base64 encoded long blobs (potential encoded secrets)
    '[A-Za-z0-9+/]{100,}={0,2}'
)

# Get staged file content (only text files, skip binaries)
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM 2>/dev/null || true)

if [ -n "$STAGED_FILES" ]; then
    for pattern in "${PATTERNS[@]}"; do
        MATCHES=$(echo "$STAGED_FILES" | xargs grep -lEn "$pattern" 2>/dev/null || true)
        if [ -n "$MATCHES" ]; then
            # Filter out false positives in .gitignore and this script itself
            REAL_MATCHES=$(echo "$MATCHES" | grep -v "pre-commit-check.sh" | grep -v ".gitignore" | grep -v "SKILL.md" | grep -v "TOOLS.md" || true)
            if [ -n "$REAL_MATCHES" ]; then
                echo "🔑 SECRET PATTERN ($pattern) found in:"
                echo "$REAL_MATCHES" | head -5
                FOUND=1
            fi
        fi
    done
fi

# ── 3. Check for large files (>5MB) that might be data dumps ──
LARGE_FILES=$(git diff --cached --name-only --diff-filter=ACM 2>/dev/null | while read f; do
    if [ -f "$f" ]; then
        SIZE=$(stat -c%s "$f" 2>/dev/null || echo 0)
        if [ "$SIZE" -gt 5242880 ]; then
            echo "📦 LARGE FILE ($(( SIZE / 1048576 ))MB): $f"
        fi
    fi
done || true)

if [ -n "$LARGE_FILES" ]; then
    echo "$LARGE_FILES"
    FOUND=1
fi

# ── Result ──
if [ "$FOUND" -eq 1 ]; then
    echo ""
    echo "❌ Sensitive data check FAILED — commit blocked"
    exit 1
else
    echo "✅ Clean — no sensitive data detected"
    exit 0
fi
