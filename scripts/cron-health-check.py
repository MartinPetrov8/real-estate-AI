#!/usr/bin/env python3
#
# Cron Health Check Script
# Monitors all scheduled jobs and reports status
#
# Usage: python3 /home/node/.openclaw/workspace/scripts/cron-health-check.py [--alert]
#   --alert: Send alert to Martin if issues found

import json
import sys
import os
from datetime import datetime, timezone, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_DIR = "/home/node/.openclaw/workspace"
LOG_FILE = os.path.join(WORKSPACE_DIR, "memory/cron-health-checks.log")
ALERT_MODE = "--alert" in sys.argv
ISSUES_FOUND = 0

def format_timestamp(ms):
    """Convert milliseconds timestamp to human readable"""
    if not ms:
        return "never"
    try:
        dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
        return dt.strftime("%Y-%m-%d %H:%M UTC")
    except:
        return "unknown"

def format_time_only(ms):
    """Convert milliseconds timestamp to time only"""
    if not ms:
        return "unknown"
    try:
        dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
        return dt.strftime("%H:%M UTC")
    except:
        return "unknown"

def main():
    global ISSUES_FOUND
    
    print("=" * 50)
    print("       CRON HEALTH CHECK REPORT")
    print("=" * 50)
    print(f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print()
    
    JOBS_FILE = "/home/node/.openclaw/cron/jobs.json"
    
    if not os.path.exists(JOBS_FILE):
        print(f"ERROR: Cannot find jobs file at {JOBS_FILE}")
        sys.exit(1)
    
    try:
        with open(JOBS_FILE, 'r') as f:
            data = json.load(f)
    except Exception as e:
        print(f"ERROR: Failed to parse jobs file: {e}")
        sys.exit(1)
    
    jobs = data.get('jobs', [])
    total = len(jobs)
    enabled = sum(1 for j in jobs if j.get('enabled', False))
    disabled = total - enabled
    
    print("📊 SUMMARY")
    print(f"   Total Jobs:    {total}")
    print(f"   Enabled:       {enabled}")
    print(f"   Disabled:      {disabled}")
    print()
    
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    stale_threshold = 48 * 60 * 60 * 1000  # 48 hours in ms
    next_24h = now_ms + 24 * 60 * 60 * 1000
    
    # Jobs with consecutive errors
    print("🔍 CHECKING FOR ISSUES")
    print()
    print("--- Jobs with Errors ---")
    
    error_jobs = [j for j in jobs if j.get('state', {}).get('consecutiveErrors', 0) > 0]
    
    if error_jobs:
        for job in error_jobs:
            state = job.get('state', {})
            print(f"   ❌ {job.get('name', 'Unnamed')}")
            print(f"      ID: {job.get('id', 'unknown')}")
            print(f"      Consecutive Errors: {state.get('consecutiveErrors', 0)}")
            print(f"      Last Status: {state.get('lastStatus', 'unknown')}")
            if state.get('lastError'):
                print(f"      Last Error: {state['lastError'][:100]}...")
            print()
            ISSUES_FOUND += 1
    else:
        print("   ✅ No jobs with consecutive errors")
    
    # Stale jobs
    print()
    print("--- Stale Jobs (not run in 48h+) ---")
    
    stale_jobs = []
    for job in jobs:
        if not job.get('enabled', False):
            continue
        state = job.get('state', {})
        last_run = state.get('lastRunAtMs')
        next_run = state.get('nextRunAtMs', now_ms)
        
        if last_run and (next_run - last_run) > stale_threshold:
            stale_jobs.append(job)
    
    if stale_jobs:
        for job in stale_jobs:
            state = job.get('state', {})
            last_run_str = format_timestamp(state.get('lastRunAtMs'))
            print(f"   ⚠️  {job.get('name', 'Unnamed')}")
            print(f"      Last Run: {last_run_str}")
            print()
            ISSUES_FOUND += 1
    else:
        print("   ✅ All enabled jobs running on schedule")
    
    # Disabled jobs
    print()
    print("--- Disabled Jobs ---")
    disabled_jobs = [j for j in jobs if not j.get('enabled', False)]
    
    if disabled_jobs:
        for job in disabled_jobs:
            print(f"   • {job.get('name', 'Unnamed')}")
        print()
        print(f"   Note: {len(disabled_jobs)} jobs are disabled. Review if any should be re-enabled.")
    else:
        print("   ✅ All jobs are enabled")
    
    # Failed last run
    print()
    print("--- Last Run Status ---")
    
    failed_jobs = [j for j in jobs if j.get('state', {}).get('lastStatus') == 'error']
    
    if failed_jobs:
        for job in failed_jobs:
            state = job.get('state', {})
            error_msg = state.get('lastError', 'unknown error')[:80]
            print(f"   ❌ {job.get('name', 'Unnamed')} - Last run failed: {error_msg}...")
            ISSUES_FOUND += 1
    else:
        print("   ✅ All recent runs completed successfully")
    
    # Upcoming runs
    print()
    print("📅 UPCOMING SCHEDULED RUNS (Next 24h)")
    print()
    
    upcoming = []
    for job in jobs:
        if not job.get('enabled', False):
            continue
        next_run = job.get('state', {}).get('nextRunAtMs')
        if next_run and next_run <= next_24h:
            upcoming.append((next_run, job.get('name', 'Unnamed')))
    
    upcoming.sort()
    
    if upcoming:
        for next_run, name in upcoming:
            time_str = format_time_only(next_run)
            print(f"   {time_str} - {name}")
    else:
        print("   No jobs scheduled in next 24h")
    
    # Footer
    print()
    print("=" * 50)
    print("           HEALTH CHECK COMPLETE")
    print("=" * 50)
    print(f"Issues Found: {ISSUES_FOUND}")
    print()
    
    # Log the check
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, 'a') as f:
        timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        f.write(f"[{timestamp}] Health check completed. Issues: {ISSUES_FOUND}\n")
    
    # Alert mode - print summary for potential messaging
    if ALERT_MODE and ISSUES_FOUND > 0:
        print("🚨 ALERT MODE: Issues detected that may need attention!")
        sys.exit(1)
    
    sys.exit(0 if ISSUES_FOUND == 0 else 1)

if __name__ == "__main__":
    main()
