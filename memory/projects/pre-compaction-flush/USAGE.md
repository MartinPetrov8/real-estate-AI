# Pre-Compaction Memory Flush - Usage Guide

## Quick Start

### 1. Manual Flush (Before Heavy Operations)

Before starting a complex task that might hit token limits:

```bash
# Save current context
bash memory/projects/pre-compaction-flush/flush-context.sh "pre-analysis-checkpoint"

# Or use the agent pattern:
# 1. Write key context to memory/projects/<project>.md
# 2. Note checkpoint in conversation
# 3. Proceed with heavy operation
```

### 2. Automatic Flush (Heartbeat)

The heartbeat now automatically checks token pressure:

```
During every heartbeat poll:
1. Estimate tokens from message count
2. If >300 messages (80% threshold):
   → Emergency flush triggered
   → Saved to memory/emergency-flush-<timestamp>.md
   → Logged to FLUSH_LOG.md
```

### 3. Recovery After Compaction

If compaction occurs and context is lost:

```bash
# 1. Check the flush log
cat memory/projects/pre-compaction-flush/FLUSH_LOG.md

# 2. Read the most recent context file
# (filename shown in log)

# 3. Summarize what was happening
# 4. Continue from saved state
```

## Integration Examples

### Before Web Scraping

```
User: Scrape 50 pages from example.com

Agent:
1. Save context: "Starting large scrape of example.com"
2. Write target URLs to memory/projects/scrape-task.md
3. Begin scraping
4. If compaction hits, recovery knows where to resume
```

### Before Multi-Step Analysis

```
User: Analyze this 1000-line log file

Agent:
1. Save context: "Pre-analysis checkpoint"
2. Note analysis goals in memory file
3. Process log file
4. Compact-aware: partial results preserved
```

## Token Estimation

Simple formula used:
```
warning_threshold = 300 messages  # ~150K tokens
critical_threshold = 350 messages # ~175K tokens
avg_tokens_per_message = 500      # conservative estimate
```

## Files Reference

| File | Purpose |
|------|---------|
| `flush-context.sh` | Manual context save |
| `auto-flush-cron.sh` | Scheduled checkpoint |
| `FLUSH_LOG.md` | History of all flushes |
| `flush-state.json` | Current state tracking |
| `README.md` | Full documentation |

## Best Practices

1. **Flush before:**
   - Large data processing
   - Multi-step workflows
   - Long-running operations
   - Complex reasoning chains

2. **Always record:**
   - Current project name
   - Last completed step
   - Next intended action
   - Any unsaved decisions

3. **Recovery checklist:**
   - Check FLUSH_LOG.md
   - Read latest context file
   - Verify project state
   - Resume from checkpoint

---
*Quick reference for using the pre-compaction flush system*
