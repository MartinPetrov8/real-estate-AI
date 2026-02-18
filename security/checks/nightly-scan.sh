#!/bin/bash
# Nightly codebase security scan
# Checks for accidentally committed secrets

WORKSPACE="/home/node/.openclaw/workspace"
REPORT=""
FOUND=0

echo "=== Nightly Security Scan $(date -u +%Y-%m-%d) ==="

# Check for common secret patterns
PATTERNS=(
  'sk-[a-zA-Z0-9]{20,}'
  'ghp_[a-zA-Z0-9]{36}'
  'AKIA[0-9A-Z]{16}'
  'xoxb-[0-9]+'
  'BEGIN.*PRIVATE KEY'
  'password\s*=\s*["\x27][^"\x27]+'
)

for pattern in "${PATTERNS[@]}"; do
  MATCHES=$(grep -rl --include="*.md" --include="*.json" --include="*.js" --include="*.ts" --include="*.py" --include="*.yaml" --include="*.yml" -E "$pattern" "$WORKSPACE" 2>/dev/null | grep -v node_modules | grep -v .git | grep -v security/checks)
  if [ -n "$MATCHES" ]; then
    REPORT="$REPORT\n⚠️ Pattern '$pattern' found in:\n$MATCHES\n"
    FOUND=1
  fi
done

# Check .gitignore
if [ -f "$WORKSPACE/.gitignore" ]; then
  for file in ".env" "credentials.json" "*.key" "*.pem"; do
    if ! grep -q "$file" "$WORKSPACE/.gitignore" 2>/dev/null; then
      REPORT="$REPORT\n⚠️ .gitignore missing: $file\n"
      FOUND=1
    fi
  done
else
  REPORT="$REPORT\n⚠️ No .gitignore found!\n"
  FOUND=1
fi

# Repo size check
REPO_SIZE=$(du -sm "$WORKSPACE" 2>/dev/null | cut -f1)
echo "Workspace size: ${REPO_SIZE}MB"

if [ $FOUND -eq 0 ]; then
  echo "✅ No security issues found"
else
  echo -e "$REPORT"
fi
