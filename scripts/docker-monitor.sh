#!/bin/bash
# Docker security monitor with Telegram alerts

BOT_TOKEN="$(jq -r '.channels.telegram.botToken' ~/.clawdbot/moltbot.json)"
CHAT_ID="6814975455"

EXPECTED_PATTERNS="openclaw-sbx|clawdbot-openclaw|chrome-standalone"

send_alert() {
    curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
        -d "chat_id=${CHAT_ID}" \
        -d "text=$1" \
        -d "parse_mode=HTML" > /dev/null
}

# Check for unexpected containers
SUSPICIOUS=$(docker ps --format "{{.Names}} {{.Image}}" | grep -v -E "$EXPECTED_PATTERNS")

if [ -n "$SUSPICIOUS" ]; then
    send_alert "⚠️ <b>SUSPICIOUS CONTAINER</b>
$SUSPICIOUS"
    echo "$(date): ALERT - $SUSPICIOUS" >> ~/clawd/logs/docker-monitor.log
fi

# Check for dangerous mounts
docker ps -q | while read cid; do
    MOUNTS=$(docker inspect "$cid" --format '{{range .Mounts}}{{.Source}}{{println}}{{end}}' 2>/dev/null)
    if echo "$MOUNTS" | grep -qE "/mnt/c|\.ssh|\.aws|\.gnupg"; then
        CNAME=$(docker inspect "$cid" --format '{{.Name}}')
        send_alert "🚨 <b>DANGEROUS MOUNT</b>
Container: $CNAME
Mount includes sensitive path"
        echo "$(date): DANGEROUS MOUNT - $CNAME" >> ~/clawd/logs/docker-monitor.log
    fi
done
