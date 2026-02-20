# Automation Dashboard

| Name | Schedule | Last Run | Last Status | Next Run |
|------|----------|----------|-------------|----------|
| Nightly Build | `0 1 * * *` (UTC) | <date> | | <time> |
| Polymarket Hourly Data | `5 * * * *` (UTC) | <date> | OK | <time> |
| Workspace Git Auto-Sync | `15 * * * *` (UTC) | <date> | OK | <time> |
| Nightly Security Scan | `30 1 * * *` (UTC) | <date> | OK | <time> |
| Hourly SQLite Backup | `30 * * * *` (UTC) | <date> | OK | <time> |
| Polymarket Full Scan | `10 */2 * * *` (UTC) | <date> | OK | <time> |
| PromoBG Daily Scrape | `0 6 * * *` (Europe/Sofia) | <date> | OK | <time> |
| Morning Brief (Weekdays) | `0 5 * * 1-5` (UTC) | <date> | Error | <time> |
| Position Monitor | `0 9,15,21 * * *` (UTC) | <date> | Error | <time> |
| End-of-Day Reflection | `0 20 * * *` (UTC) | <date> | Error | <time> |
| Memory Archive | `30 23 * * *` (Europe/Sofia) | <date> | Error | <time> |
| Daily Stats Capture | `55 23 * * *` (UTC) | <date> | Error | <time> |
| Cookie Overnight Queue | `0 23 * * *` (UTC) | <date> | OK | <time> |

*Last updated: <current_time>*