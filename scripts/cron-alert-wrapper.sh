#!/bin/bash
#
# Cron Alert Wrapper
# Runs cron health check and sends alert to Martin if issues found
#
# Usage: bash /home/node/.openclaw/workspace/scripts/cron-alert-wrapper.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="/home/node/.openclaw/workspace"
ALERT_FILE="$WORKSPACE_DIR/memory/.pending-cron-alert"
TTL_FILE="$WORKSPACE_DIR/memory/.cron-alert-ttl"

# Run health check in alert mode
OUTPUT=$(python3 "$SCRIPT_DIR/cron-health-check.py" --alert 2>&1)
EXIT_CODE=$?

# If no issues, exit silently
if [ $EXIT_CODE -eq 0 ]; then
    exit 0
fi

# Check cooldown (15 min between alerts)
if [ -f "$TTL_FILE" ]; then
    LAST_ALERT=$(cat "$TTL_FILE")
    NOW=$(date +%s)
    ELAPSED=$((NOW - LAST_ALERT))
    
    if [ $ELAPSED -lt 900 ]; then
        # Still in cooldown, log but don't alert
        echo "Issues found but in cooldown period (${ELAPSED}s < 900s)"
        exit 0
    fi
fi

# Extract issue counts and job names from output
ERROR_JOBS=$(echo "$OUTPUT" | grep -A 20 "Jobs with Errors" | grep "❌" | head -5)
FAILED_JOBS=$(echo "$OUTPUT" | grep -A 20 "Last Run Status" | grep "❌" | head -3)
ISSUES_COUNT=$(echo "$OUTPUT" | grep "Issues Found:" | awk '{print $NF}')

# Build alert message
ALERT_MSG="🚨 CRON FAILURE ALERT

Time: $(date -u '+%Y-%m-%d %H:%M UTC')
Issues Found: ${ISSUES_COUNT:-unknown}

"

if echo "$OUTPUT" | grep -q "Jobs with Errors"; then
    ALERT_MSG+="❌ Jobs with consecutive errors:
$ERROR_JOBS

"
fi

if echo "$OUTPUT" | grep -q "Last run failed"; then
    ALERT_MSG+="💥 Recent failures:
$FAILED_JOBS

"
fi

ALERT_MSG+="Run: \`python3 scripts/cron-health-check.py\` for full report"

# Write alert file for agent pickup
echo "$ALERT_MSG" > "$ALERT_FILE"

# Update TTL
date +%s > "$TTL_FILE"

# Return the alert message so cron can deliver it
echo "$ALERT_MSG"

exit 1
