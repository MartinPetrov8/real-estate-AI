#!/bin/bash
# timestamp-memory.sh - Add timestamped entries to daily memory files
# Usage: ./timestamp-memory.sh "your memory entry" [tag]

# Configuration
MEMORY_DIR="memory"
TODAY=$(date +%Y-%m-%d)
TIMESTAMP=$(date '+%H:%M')
DAILY_FILE="$MEMORY_DIR/$TODAY.md"

# Function to ensure daily file exists with proper header
ensure_daily_file() {
    if [ ! -f "$DAILY_FILE" ]; then
        mkdir -p "$MEMORY_DIR"
        cat > "$DAILY_FILE" << EOF
# Daily Memory - $TODAY

## Context
*Brief summary of today's major activities*

## Entries

EOF
    fi
}

# Function to add timestamped entry
add_entry() {
    local entry="$1"
    local tag="$2"
    
    ensure_daily_file
    
    if [ -n "$tag" ]; then
        echo "- **$TIMESTAMP** [$tag] $entry" >> "$DAILY_FILE"
    else
        echo "- **$TIMESTAMP** $entry" >> "$DAILY_FILE"
    fi
    
    echo "✓ Added to $DAILY_FILE: [$tag] $entry"
}

# Function to show help
show_help() {
    cat << EOF
Usage: $0 "memory entry" [tag]

Tags available:
  decision  - Important choices made
  lesson    - Things learned
  todo      - Action items
  note      - General observations
  preference- User preferences discovered
  error     - Mistakes or issues to remember

Examples:
  $0 "Martin prefers direct responses" preference
  $0 "Sandbox paths don't persist via exec" lesson
  $0 "Need to follow up on Polymarket positions" todo
  $0 "Updated memory templates structure" note
EOF
}

# Main logic
if [ $# -eq 0 ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
    show_help
    exit 0
fi

add_entry "$1" "$2"