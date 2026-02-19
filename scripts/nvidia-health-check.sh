#!/bin/bash
# NVIDIA Kimi K2.5 Health Check (v2 - auto-failover support)
# Returns: HEALTHY, DOWN|<http_code>, or RECOVERED
# State file tracks current failover status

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

# Read previous state
PREV_STATUS="healthy"
FAILOVER_ACTIVE="false"
if [ -f "$STATUS_FILE" ]; then
  PREV_STATUS=$(python3 -c "import json; print(json.load(open('$STATUS_FILE')).get('status','healthy'))" 2>/dev/null || echo "healthy")
  FAILOVER_ACTIVE=$(python3 -c "import json; print(json.load(open('$STATUS_FILE')).get('failover_active','false'))" 2>/dev/null || echo "false")
fi

if [ "$HTTP_CODE" = "200" ]; then
  if [ "$FAILOVER_ACTIVE" = "true" ] || [ "$FAILOVER_ACTIVE" = "True" ]; then
    # Was failed over, now recovered
    echo "{\"status\":\"healthy\",\"http_code\":200,\"checked_at\":\"$TIMESTAMP\",\"failover_active\":false,\"recovered_at\":\"$TIMESTAMP\"}" > "$STATUS_FILE"
    echo "RECOVERED"
  else
    echo "{\"status\":\"healthy\",\"http_code\":200,\"checked_at\":\"$TIMESTAMP\",\"failover_active\":false}" > "$STATUS_FILE"
    echo "HEALTHY"
  fi
  exit 0
else
  echo "{\"status\":\"down\",\"http_code\":\"$HTTP_CODE\",\"error\":\"$(echo $BODY | head -c 200)\",\"checked_at\":\"$TIMESTAMP\",\"failover_active\":$FAILOVER_ACTIVE,\"prev_status\":\"$PREV_STATUS\"}" > "$STATUS_FILE"
  echo "DOWN|$HTTP_CODE"
  exit 1
fi
