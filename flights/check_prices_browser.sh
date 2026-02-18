#!/bin/bash
# Flight Price Checker using OpenClaw Browser Automation
# This script uses the openclaw browser tool to check flight prices

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JSON_FILE="$SCRIPT_DIR/sof-bud-jun2026.json"
DEPARTURE="2026-06-11"
RETURN="2026-06-16"
FROM="SOF"
TO="BUD"

echo "============================================================"
echo "Flight Price Checker - Browser Automation"
echo "============================================================"
echo "Route: $FROM -> $TO"
echo "Departure: $DEPARTURE, Return: $RETURN"
echo ""

# Check if openclaw CLI is available
if ! command -v openclaw &> /dev/null; then
    echo "❌ Error: openclaw CLI not found"
    echo "Please ensure OpenClaw is installed and in PATH"
    exit 1
fi

# Build Google Flights URL
URL="https://www.google.com/travel/flights?q=Flights%20to%20${TO}%20from%20${FROM}%20on%20${DEPARTURE}%20through%20${RETURN}"

echo "Opening Google Flights..."
echo "URL: $URL"
echo ""

# Use openclaw browser to open the page and get snapshot
# This requires the browser service to be running
SNAPSHOT=$(openclaw browser open "$URL" --sandbox 2>&1) || {
    echo "❌ Failed to open browser. Browser service may not be running."
    echo "Try: openclaw browser start"
    exit 1
}

# Extract prices from the snapshot (this would need to be parsed)
# For now, we output the snapshot for manual review
echo "Browser snapshot captured."
echo "$SNAPSHOT" | head -100

echo ""
echo "✓ Check complete. Manual price extraction may be needed."
exit 0
