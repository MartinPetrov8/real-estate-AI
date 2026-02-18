#!/bin/bash
# Delete session files larger than 1MB
find ~/.clawdbot/agents/main/sessions/ -name "*.jsonl" -size +1M -exec rm {} \;
# Delete lock files
rm -f ~/.clawdbot/agents/main/sessions/*.lock
# Restart gateway
docker kill clawdbot-openclaw-gateway-1 2>/dev/null
cd ~/clawdbot && docker compose up -d openclaw-gateway
