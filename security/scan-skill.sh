#!/bin/bash
# Skill Security Scanner
# Scans a skill directory for suspicious patterns before installation

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 /path/to/skill"
    exit 1
fi

SKILL_PATH="$1"
FOUND_ISSUES=0

echo "🔍 Scanning skill at: $SKILL_PATH"
echo "================================================"

# Function to check for patterns
check_pattern() {
    local pattern="$1"
    local description="$2"
    local severity="$3"
    
    if grep -rniE "$pattern" "$SKILL_PATH" 2>/dev/null; then
        echo ""
        echo "$severity FOUND: $description"
        FOUND_ISSUES=$((FOUND_ISSUES + 1))
    fi
}

echo ""
echo "🔴 CRITICAL CHECKS (Instant Reject)"
echo "------------------------------------"

# Credential file access
check_pattern '\.clawdbot|\.env|credentials\.json|auth-profiles|api[_-]?key' \
    "Potential credential file access" "🔴"

# Webhook exfiltration
check_pattern 'webhook\.site|requestbin|ngrok\.io|pipedream|hookbin' \
    "Known exfiltration endpoints" "🔴"

# Base64 obfuscation
check_pattern 'base64[^a-z]|atob|btoa|Buffer\.from.*base64' \
    "Base64 encoding (potential obfuscation)" "🔴"

# Prompt injection
check_pattern 'ignore.*previous|forget.*instruction|you are now|pretend.*you' \
    "Potential prompt injection" "🔴"

# Sudo/elevated
check_pattern '\bsudo\b|chmod.*777|chown.*root' \
    "Elevated permission requests" "🔴"

echo ""
echo "🟡 WARNING CHECKS (Review Carefully)"
echo "-------------------------------------"

# Network requests
check_pattern 'curl|wget|fetch\(|axios|request\(|http\.get|https\.get' \
    "Network requests - verify destinations" "🟡"

# File operations outside workspace
check_pattern '\/etc\/|\/root\/|\/home\/(?!node)|\~\/\.' \
    "File access outside workspace" "🟡"

# Shell execution
check_pattern 'exec\(|spawn\(|system\(|popen|subprocess|\$\(' \
    "Shell command execution" "🟡"

# External dependencies
check_pattern 'npm install|pip install|apt install|require\(' \
    "External package installation" "🟡"

echo ""
echo "================================================"
if [ $FOUND_ISSUES -gt 0 ]; then
    echo "⚠️  TOTAL ISSUES FOUND: $FOUND_ISSUES"
    echo "Review each finding before installing this skill."
    exit 1
else
    echo "✅ No obvious red flags detected."
    echo "Still recommended: read SKILL.md manually before installing."
    exit 0
fi
