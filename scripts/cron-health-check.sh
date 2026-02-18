#!/usr/bin/env bash
#
# Cron Health Check Script
# Monitors all scheduled jobs and reports status
#
# Usage: bash /home/node/.openclaw/workspace/scripts/cron-health-check.sh [--alert]
#   --alert: Send alert to Martin if issues found

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="/home/node/.openclaw/workspace"
LOG_FILE="$WORKSPACE_DIR/memory/cron-health-checks.log"
ALERT_MODE=false
ISSUES_FOUND=0

# Parse arguments
for arg in "$@"; do
    case $arg in
        --alert) ALERT_MODE=true ;;
    esac
done

# Colors for terminal output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "========================================"
echo "       CRON HEALTH CHECK REPORT"
echo "========================================"
echo "Generated: $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo ""

# Get cron list via the cron tool (called via openclaw if available, or direct)
# Since we can't easily call the cron tool from bash, we'll parse the jobs.json directly
JOBS_FILE="/home/node/.openclaw/cron/jobs.json"

if [[ ! -f "$JOBS_FILE" ]]; then
    echo "ERROR: Cannot find jobs file at $JOBS_FILE"
    exit 1
fi

# Count total jobs
TOTAL_JOBS=$(jq '.jobs | length' "$JOBS_FILE")
ENABLED_JOBS=$(jq '[.jobs[] | select(.enabled == true)] | length' "$JOBS_FILE")
DISABLED_JOBS=$(jq '[.jobs[] | select(.enabled == false)] | length' "$JOBS_FILE")

echo "📊 SUMMARY"
echo "   Total Jobs:    $TOTAL_JOBS"
echo "   Enabled:       $ENABLED_JOBS"
echo "   Disabled:      $DISABLED_JOBS"
echo ""

# Check for jobs with errors
echo "🔍 CHECKING FOR ISSUES"
echo ""

# Jobs with consecutive errors
echo "--- Jobs with Errors ---"
ERROR_JOBS=$(jq -r '.jobs[] | select(.state.consecutiveErrors // 0 > 0) | [.id, .name, .state.consecutiveErrors, .state.lastStatus] | @tsv' "$JOBS_FILE" 2>/dev/null || true)

if [[ -n "$ERROR_JOBS" ]]; then
    echo "$ERROR_JOBS" | while IFS=$'\t' read -r id name errors status; do
        echo "   ❌ $name"
        echo "      ID: $id"
        echo "      Consecutive Errors: $errors"
        echo "      Last Status: $status"
        echo ""
        ((ISSUES_FOUND++)) || true
    done
else
    echo "   ✅ No jobs with consecutive errors"
fi

# Jobs that haven't run recently (over 48 hours for daily jobs)
echo ""
echo "--- Stale Jobs (not run in 48h+) ---"
NOW=$(date +%s)
STALE_THRESHOLD=$((48 * 60 * 60 * 1000)) # 48 hours in milliseconds

STALE_JOBS=$(jq -r --argjson now_ms "$((NOW * 1000))" --argjson threshold "$STALE_THRESHOLD" \
    '.jobs[] | select(.enabled == true and .state.lastRunAtMs != null and ((.state.nextRunAtMs // $now_ms) - .state.lastRunAtMs) > $threshold) | [.id, .name, .state.lastRunAtMs] | @tsv' "$JOBS_FILE" 2>/dev/null || true)

if [[ -n "$STALE_JOBS" ]]; then
    echo "$STALE_JOBS" | while IFS=$'\t' read -r id name last_run; do
        LAST_RUN_HUMAN=$(date -d "@$(($last_run / 1000))" '+%Y-%m-%d %H:%M UTC' 2>/dev/null || echo "unknown")
        echo "   ⚠️  $name"
        echo "      Last Run: $LAST_RUN_HUMAN"
        echo ""
        ((ISSUES_FOUND++)) || true
    done
else
    echo "   ✅ All enabled jobs running on schedule"
fi

# Disabled jobs that might need attention
echo ""
echo "--- Disabled Jobs ---"
if [[ $DISABLED_JOBS -gt 0 ]]; then
    jq -r '.jobs[] | select(.enabled == false) | "   • " + .name' "$JOBS_FILE"
    echo ""
    echo "   Note: $DISABLED_JOBS jobs are disabled. Review if any should be re-enabled."
else
    echo "   ✅ All jobs are enabled"
fi

# Recently failed jobs (lastStatus = error)
echo ""
echo "--- Last Run Status ---"
FAILED_JOBS=$(jq -r '.jobs[] | select(.state.lastStatus == "error") | [.name, .state.lastError // "unknown error"] | @tsv' "$JOBS_FILE" 2>/dev/null || true)

if [[ -n "$FAILED_JOBS" ]]; then
    echo "$FAILED_JOBS" | while IFS=$'\t' read -r name error; do
        echo "   ❌ $name - Last run failed: $error"
        ((ISSUES_FOUND++)) || true
    done
else
    echo "   ✅ All recent runs completed successfully"
fi

# Next scheduled runs
echo ""
echo "📅 UPCOMING SCHEDULED RUNS (Next 24h)"
echo ""
NEXT_24H=$((NOW * 1000 + 24 * 60 * 60 * 1000))

jq -r --argjson next_24h "$NEXT_24H" --argjson now_ms "$((NOW * 1000))" \
    '.jobs[] | select(.enabled == true and .state.nextRunAtMs != null and .state.nextRunAtMs <= $next_24h) | [.state.nextRunAtMs, .name] | @tsv' "$JOBS_FILE" 2>/dev/null | \
    sort -n | \
    while IFS=$'\t' read -r ts name; do
        RUN_TIME=$(date -d "@$((ts / 1000))" '+%H:%M %Z' 2>/dev/null || echo "unknown")
        echo "   $RUN_TIME - $name"
    done

echo ""
echo "========================================"
echo "           HEALTH CHECK COMPLETE"
echo "========================================"
echo "Issues Found: $ISSUES_FOUND"
echo ""

# Log the check
mkdir -p "$(dirname "$LOG_FILE")"
echo "[$(date -u '+%Y-%m-%d %H:%M:%S')] Health check completed. Issues: $ISSUES_FOUND" >> "$LOG_FILE"

# Exit with appropriate code
if [[ $ISSUES_FOUND -gt 0 ]]; then
    exit 1
else
    exit 0
fi
