# HEARTBEAT.md - Periodic Checks

Use heartbeat productively. Don't just reply HEARTBEAT_OK.

---

## Token Usage & Pre-Compaction Monitoring

**NEW:** Automatic context flush before compaction.

### Check Token Pressure
```
1. Estimate token usage from message count
2. If >80% of typical limit (~160K tokens):
   → Run memory flush protocol
   → Save to memory/emergency-flush.md
   → Log to memory/projects/pre-compaction-flush/FLUSH_LOG.md
```

**Estimation formula:**
- Message count × 500 tokens (conservative average)
- Warning at 300+ messages
- Critical at 350+ messages

### Flush Protocol
```
When triggered:
1. Identify current project/context
2. Write key state to appropriate memory file
3. Record flush in FLUSH_LOG.md with:
   - Timestamp
   - Reason (auto/manual/cron)
   - Context saved
4. Mark checkpoint complete
```

---

## Standard Checks (Rotate Daily)

### Active Projects Health
- [ ] Any projects with stale status (>7 days)?
- [ ] Any pending decisions requiring attention?
- [ ] Tasks in tasks/pending.md > 3 days old?

### Memory Hygiene
- [ ] Daily file exists for today?
- [ ] MEMORY.md updated this week?
- [ ] Any memory files >50KB (need cleanup)?

### Cron Status
- [ ] All scheduled jobs healthy? (check CRONS.md)
- [ ] Any missed runs to investigate?

---

## When to Reach Out

**ALERT Martin on:**
- Emergency flush triggered (token pressure critical)
- Project needs decision/input
- Cron job failure detected
- Calendar event <2h away
- >8h since last communication

**Stay quiet (HEARTBEAT_OK):**
- Late night (23:00-08:00) unless urgent
- No new activity since last check
- Already checked <30 min ago

---

## Quick Checklist Template

```
Last check: [timestamp]
Token usage: [estimate/OK/WARNING/CRITICAL]
Projects: [status summary]
Memory: [OK/stale]
Alerts: [none/list]
Action: [HEARTBEAT_OK or alert details]
```

---
*Include token monitoring in every heartbeat check.*
