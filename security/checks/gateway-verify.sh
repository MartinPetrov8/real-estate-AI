#!/bin/bash
# Weekly gateway security verification
echo "=== Gateway Security Check $(date -u +%Y-%m-%d) ==="

ISSUES=0

# Check gateway is running
if ! pgrep -f "openclaw" > /dev/null 2>&1; then
  echo "⚠️ Gateway process not found"
  ISSUES=1
fi

# Check for unexpected listening ports
OPEN_PORTS=$(ss -tlnp 2>/dev/null | grep -v "127.0.0.1\|::1" | grep LISTEN)
if [ -n "$OPEN_PORTS" ]; then
  echo "⚠️ Non-localhost listeners found:"
  echo "$OPEN_PORTS"
  ISSUES=1
fi

# List cron jobs for audit
echo ""
echo "Active cron jobs (verify no unauthorized entries):"
echo "(Check via OpenClaw cron list)"

if [ $ISSUES -eq 0 ]; then
  echo "✅ Gateway security checks passed"
fi
