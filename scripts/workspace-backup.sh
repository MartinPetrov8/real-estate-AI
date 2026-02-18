#!/bin/bash
# ── Cookie's Workspace Auto-Sync ──
# Hourly git sync with conflict detection and sensitive data guard.
# Usage: bash scripts/workspace-backup.sh
set -euo pipefail

WORKSPACE_DIR="/home/node/.openclaw/workspace"
REPO_URL="https://${GITHUB_TOKEN}@github.com/MartinPetrov8/wsl-openclaw-backup.git"
BRANCH="main"
LOG_FILE="${WORKSPACE_DIR}/.backup.log"

cd "$WORKSPACE_DIR" || exit 1

# ── Ensure git config ──
git config user.email "cookie@openclaw.local"
git config user.name "Cookie (AI Agent)"
git config --global --add safe.directory "$WORKSPACE_DIR" 2>/dev/null || true

# ── Init if needed ──
if [ ! -d ".git" ]; then
    git init
    git remote add origin "$REPO_URL"
    git branch -M "$BRANCH"
fi
git remote set-url origin "$REPO_URL"

# ── Run pre-commit sensitive data check ──
SENSITIVE_CHECK=$("${WORKSPACE_DIR}/scripts/pre-commit-check.sh" 2>&1) || {
    echo "CONFLICT:SENSITIVE"
    echo "⚠️ SENSITIVE DATA DETECTED - sync blocked"
    echo "$SENSITIVE_CHECK"
    echo "$(date -u '+%Y-%m-%d %H:%M UTC') - ✗ BLOCKED: sensitive data detected" >> "$LOG_FILE"
    exit 1
}

# ── Check for changes ──
if [ -z "$(git status --porcelain)" ]; then
    echo "$(date -u '+%Y-%m-%d %H:%M UTC') - No changes" >> "$LOG_FILE"
    echo "NO_CHANGES"
    exit 0
fi

# ── Build commit message with stats ──
MODIFIED=$(git diff --name-only 2>/dev/null | wc -l)
NEW=$(git ls-files --others --exclude-standard 2>/dev/null | wc -l)
DELETED=$(git diff --name-only --diff-filter=D 2>/dev/null | wc -l)
TIMESTAMP=$(date -u '+%Y-%m-%d %H:%M UTC')
TAG_NAME="sync-$(date -u '+%Y%m%d-%H%M')"

MSG="sync: ${TIMESTAMP}"
[ "$MODIFIED" -gt 0 ] && MSG="${MSG} | ${MODIFIED} modified"
[ "$NEW" -gt 0 ] && MSG="${MSG} | ${NEW} new"
[ "$DELETED" -gt 0 ] && MSG="${MSG} | ${DELETED} deleted"

# ── Stage and commit ──
git add -A
git commit -m "$MSG" || {
    echo "$(date -u '+%Y-%m-%d %H:%M UTC') - Nothing to commit after staging" >> "$LOG_FILE"
    echo "NO_CHANGES"
    exit 0
}

# ── Tag with timestamp ──
git tag -a "$TAG_NAME" -m "$MSG" 2>/dev/null || true

# ── Fetch remote to detect conflicts ──
git fetch origin "$BRANCH" 2>/dev/null || true

# Check if remote has diverged
LOCAL=$(git rev-parse HEAD 2>/dev/null)
REMOTE=$(git rev-parse "origin/${BRANCH}" 2>/dev/null || echo "none")
BASE=$(git merge-base HEAD "origin/${BRANCH}" 2>/dev/null || echo "none")

if [ "$REMOTE" != "none" ] && [ "$LOCAL" != "$REMOTE" ] && [ "$BASE" != "$REMOTE" ]; then
    # Remote has changes we don't have — potential conflict
    # Try rebase, but abort on conflict
    if ! git pull --rebase origin "$BRANCH" 2>&1; then
        git rebase --abort 2>/dev/null || true
        echo "CONFLICT:MERGE"
        echo "⚠️ MERGE CONFLICT detected — manual resolution needed"
        echo "Local commit: $LOCAL"
        echo "Remote HEAD: $REMOTE"
        echo "$(date -u '+%Y-%m-%d %H:%M UTC') - ✗ CONFLICT: merge conflict, needs manual resolution" >> "$LOG_FILE"
        exit 1
    fi
fi

# ── Push ──
if git push origin "$BRANCH" --tags 2>&1; then
    echo "$(date -u '+%Y-%m-%d %H:%M UTC') - ✓ ${MSG} [${TAG_NAME}]" >> "$LOG_FILE"
    echo "SUCCESS"
    echo "$MSG"
else
    echo "CONFLICT:PUSH"
    echo "⚠️ Push failed"
    echo "$(date -u '+%Y-%m-%d %H:%M UTC') - ✗ Push failed" >> "$LOG_FILE"
    exit 1
fi

# ── Rotate log if >1MB ──
if [ -f "$LOG_FILE" ] && [ "$(stat -c%s "$LOG_FILE" 2>/dev/null || echo 0)" -gt 1048576 ]; then
    mv "$LOG_FILE" "${LOG_FILE}.old"
fi
