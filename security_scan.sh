#!/bin/bash
# Check for unknown users in last hour
docker logs clawdbot-openclaw-gateway-1 --since 1h 2>&1 | grep -i "telegram" | grep -v "martinpetrov\|New_hope_for_cookie" > /tmp/unknown_messages.log

if [ -s /tmp/unknown_messages.log ]; then
    echo "⚠️ ALERT: Unknown messages detected:"
    cat /tmp/unknown_messages.log
fi
