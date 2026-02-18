#!/bin/bash
# NVIDIA Kimi K2.5 Health Check
# Pings the API with a simple request, alerts Martin if down
# Used by cron job every 6 hours

API_URL="https://integrate.api.nvidia.com/v1/chat/completions"
API_KEY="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"
STATUS_FILE="/home/node/.openclaw/workspace/memory/nvidia-api-status.json"

# Simple health check - non-streaming, minimal tokens
RESPONSE=$(curl -s -w "\n%{http_code}" --max-time 30 "$API_URL" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"moonshotai/kimi-k2.5","messages":[{"role":"user","content":"ping"}],"max_tokens":5,"stream":false}' 2>&1)

HTTP_CODE=$(echo "$RESPONSE" | tail -1)
BODY=$(echo "$RESPONSE" | head -n -1)

TIMESTAMP=$(date -u +%Y-%m-%dT%H:%M:%SZ)

if [ "$HTTP_CODE" = "200" ]; then
  echo "{\"status\":\"healthy\",\"http_code\":$HTTP_CODE,\"checked_at\":\"$TIMESTAMP\"}" > "$STATUS_FILE"
  echo "HEALTHY"
  exit 0
else
  # Check previous status
  PREV_STATUS="unknown"
  if [ -f "$STATUS_FILE" ]; then
    PREV_STATUS=$(python3 -c "import json; print(json.load(open('$STATUS_FILE')).get('status','unknown'))" 2>/dev/null || echo "unknown")
  fi
  
  echo "{\"status\":\"down\",\"http_code\":\"$HTTP_CODE\",\"error\":\"$(echo $BODY | head -c 200)\",\"checked_at\":\"$TIMESTAMP\",\"prev_status\":\"$PREV_STATUS\"}" > "$STATUS_FILE"
  echo "DOWN|$HTTP_CODE|$BODY"
  exit 1
fi
