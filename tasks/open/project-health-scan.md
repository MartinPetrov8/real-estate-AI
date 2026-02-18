---
id: project-health-scan
status: open
priority: low
created: 2026-02-16
owner: cookie
tags: [maintenance, projects]
estimate: 15m
recurring: weekly
---
# Weekly Project Health Scan

## Check
- Projects with no LOG.md entry in 48h
- PLAN.md files with no progress in 7 days
- Stalled tasks in tasks/in-progress/

## Output
Append alerts to `tasks/project-health-alerts.md`
