#!/bin/bash
# ── Cookie's Workspace Backup to GitHub ──
# Pushes workspace changes to private GitHub repo.
# Usage: bash scripts/workspace-backup.sh
# Cron: every 3 hours via OpenClaw cron
set -e

WORKSPACE_DIR="/home/node/.openclaw/workspace"
REPO_URL="https://${GITHUB_TOKEN}@github.com/MartinPetrov8/wsl-openclaw-backup.git"
BRANCH="main"
LOG_FILE="${WORKSPACE_DIR}/.backup.log"

cd "$WORKSPACE_DIR" || exit 1

# Configure git identity
git config user.email "cookie@openclaw.local"
git config user.name "Cookie (AI Agent)"

# Init repo if needed
if [ ! -d ".git" ]; then
    git init
    git remote add origin "$REPO_URL"
    git branch -M "$BRANCH"
fi

# Ensure remote URL is current (token may rotate)
git remote set-url origin "$REPO_URL"

# Check for changes
if [ -z "$(git status --porcelain)" ]; then
    echo "$(date -u '+%Y-%m-%d %H:%M UTC') - No changes" >> "$LOG_FILE"
    exit 0
fi

# Count changes for commit message
MODIFIED=$(git diff --name-only 2>/dev/null | wc -l)
NEW=$(git ls-files --others --exclude-standard 2>/dev/null | wc -l)
DELETED=$(git diff --name-only --diff-filter=D 2>/dev/null | wc -l)
TIMESTAMP=$(date -u '+%Y-%m-%d %H:%M UTC')

# Build commit message
MSG="backup: ${TIMESTAMP}"
[ "$MODIFIED" -gt 0 ] && MSG="${MSG} | ${MODIFIED} modified"
[ "$NEW" -gt 0 ] && MSG="${MSG} | ${NEW} new"
[ "$DELETED" -gt 0 ] && MSG="${MSG} | ${DELETED} deleted"

# Stage all changes
git add -A

# Commit
git commit -m "$MSG" || {
    echo "${TIMESTAMP} - Nothing to commit after staging" >> "$LOG_FILE"
    exit 0
}

# Push (with pull --rebase if remote diverged)
if git push origin "$BRANCH" 2>&1; then
    echo "${TIMESTAMP} - ✓ ${MSG}" >> "$LOG_FILE"
else
    echo "${TIMESTAMP} - Push failed, trying pull --rebase" >> "$LOG_FILE"
    git pull --rebase origin "$BRANCH" 2>&1 || {
        echo "${TIMESTAMP} - ✗ Rebase failed" >> "$LOG_FILE"
        git rebase --abort 2>/dev/null || true
        exit 1
    }
    git push origin "$BRANCH" 2>&1 || {
        echo "${TIMESTAMP} - ✗ Push failed after rebase" >> "$LOG_FILE"
        exit 1
    }
    echo "${TIMESTAMP} - ✓ ${MSG} (after rebase)" >> "$LOG_FILE"
fi

# Rotate log if >1MB
if [ -f "$LOG_FILE" ] && [ "$(stat -c%s "$LOG_FILE" 2>/dev/null || echo 0)" -gt 1048576 ]; then
    mv "$LOG_FILE" "${LOG_FILE}.old"
fi
