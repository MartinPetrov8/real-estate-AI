# Task Schema

Every task is a markdown file with YAML frontmatter.

## Required Fields
```yaml
---
id: unique-slug              # kebab-case, used for filename
status: open                 # open | in-progress | blocked | done
priority: medium             # critical | high | medium | low
created: 2026-02-16          # ISO date
---
```

## Optional Fields
```yaml
---
owner: cookie                # who's responsible
due: 2026-02-20              # deadline (ISO date)
project: polymarket          # parent project slug
tags: [research, automation] # categorization
estimate: 2h                 # time estimate
depends_on: [other-task-id]  # blocked by these tasks
blocked_reason: "waiting..." # why it's blocked
completed: 2026-02-18        # when finished
---
```

## File Naming
- Filename = `{id}.md`
- Location = `tasks/{status}/` directory

## Directory Structure
```
tasks/
├── _SCHEMA.md          # this file
├── open/               # not started
├── in-progress/        # being worked on
├── blocked/            # waiting on something
└── done/               # completed (archive weekly)
```

## Status Transitions
```
open → in-progress → done
         ↓     ↑
       blocked
```

## Querying Tasks
```bash
# Find high-priority open tasks
grep -l "priority: high" tasks/open/*.md

# Find tasks by project
grep -l "project: polymarket" tasks/*/*.md

# Count by status
ls tasks/open/ | wc -l
```
