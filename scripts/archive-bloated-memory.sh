#!/bin/bash
# Auto-archive memory files over 100 lines
# Runs daily at 23:30 Sofia time

WORKSPACE="/host-workspace"
MEMORY_DIR="$WORKSPACE/memory/projects"
ARCHIVE_DIR="$WORKSPACE/memory/projects/archive"
LOG_FILE="$WORKSPACE/memory/archive-log.md"

mkdir -p "$ARCHIVE_DIR"

echo "## Archive Run $(date +%Y-%m-%d\ %H:%M)" >> "$LOG_FILE"

archived=0
for filepath in "$MEMORY_DIR"/*.md; do
  [ -f "$filepath" ] || continue
  filename=$(basename "$filepath" .md)
  lines=$(wc -l < "$filepath")
  
  if [ "$lines" -gt 100 ]; then
    echo "- Archived $filename.md ($lines lines → 55)" >> "$LOG_FILE"
    
    # Keep header (5 lines) + archive note + last 50 lines
    head -5 "$filepath" > /tmp/trimmed.md
    echo -e "\n<!-- Archived $(date +%Y-%m-%d): see archive/${filename}-$(date +%Y%m%d).md -->\n" >> /tmp/trimmed.md
    tail -50 "$filepath" >> /tmp/trimmed.md
    
    # Save full to archive
    cp "$filepath" "$ARCHIVE_DIR/${filename}-$(date +%Y%m%d).md"
    mv /tmp/trimmed.md "$filepath"
    
    ((archived++))
  fi
done

if [ "$archived" -eq 0 ]; then
  echo "- No files over 100 lines" >> "$LOG_FILE"
fi

echo "" >> "$LOG_FILE"
echo "Archived $archived files"
