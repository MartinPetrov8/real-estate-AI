#!/bin/bash
# Automated Context Flush - Runs via cron
# Performs periodic memory checkpoint regardless of token pressure

WORKSPACE="/workspace"
FLUSH_DIR="$WORKSPACE/memory/projects/pre-compaction-flush"
TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M:%S UTC")

# Create checkpoint
checkpoint_file="$FLUSH_DIR/checkpoint-$(date -u +%Y%m%d-%H%M%S).md"

cat > "$checkpoint_file" << EOF
# Scheduled Context Checkpoint
**Timestamp:** $TIMESTAMP
**Type:** Periodic auto-save

## Workspace Status

### Projects
$(find $WORKSPACE/projects -maxdepth 1 -type d 2>/dev/null | tail -n +2 | sed "s|$WORKSPACE/projects/|- |" || echo "- None")

### Active Memory
$(ls -1 $WORKSPACE/memory/*.md 2>/dev/null | sed 's|.*/|- |' || echo "- None")

### Pending Tasks
$(cat $WORKSPACE/tasks/pending.md 2>/dev/null | grep "^- \[ \]" | head -5 || echo "- No pending tasks")

### Recent Activity
$(find $WORKSPACE -name "*.md" -mtime -0.5 -exec basename {} \; 2>/dev/null | sort -u | head -10 | sed 's/^/- /' || echo "- No recent activity")

---
*Auto-generated checkpoint*
EOF

# Update log
echo "| $TIMESTAMP | cron | $checkpoint_file | Periodic checkpoint |" >> "$FLUSH_DIR/FLUSH_LOG.md"

echo "✓ Checkpoint saved: $checkpoint_file"
