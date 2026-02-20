#!/usr/bin/env python3
"""
Daily Stats Tracker — Ops + Projects combined.
SQLite-backed. Two tables:
  1. ops_daily    — Cookie operational stats per day
  2. project_daily — Per-project metrics per day

Usage:
  python3 daily_stats.py init                  # Create DB
  python3 daily_stats.py log-ops [date]        # Log today's ops from gateway logs
  python3 daily_stats.py log-project <name> [date] key=val key=val ...
  python3 daily_stats.py report [date|week|month|all]
  python3 daily_stats.py project-report <name> [days=30]
"""

import sqlite3
import json
import glob
import re
import os
import sys
from datetime import datetime, timedelta, timezone
from collections import defaultdict
from pathlib import Path

DB_PATH = Path(__file__).parent / "daily_stats.db"

# ── Schema ──────────────────────────────────────────────

SCHEMA = """
CREATE TABLE IF NOT EXISTS ops_daily (
    date TEXT PRIMARY KEY,
    total_runs INTEGER DEFAULT 0,
    total_duration_ms INTEGER DEFAULT 0,
    input_tokens_est INTEGER DEFAULT 0,
    output_tokens_est INTEGER DEFAULT 0,
    cost_est_usd REAL DEFAULT 0,
    runs_by_model TEXT DEFAULT '{}',       -- JSON: {model: count}
    runs_by_task TEXT DEFAULT '{}',        -- JSON: {task_type: count}
    tools_used TEXT DEFAULT '{}',          -- JSON: {tool: count}
    cron_runs INTEGER DEFAULT 0,
    subagent_spawns INTEGER DEFAULT 0,
    errors INTEGER DEFAULT 0,
    channels TEXT DEFAULT '{}',            -- JSON: {channel: count}
    unique_sessions INTEGER DEFAULT 0,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS project_daily (
    date TEXT NOT NULL,
    project TEXT NOT NULL,
    metrics TEXT DEFAULT '{}',             -- JSON: arbitrary key-value metrics
    notes TEXT DEFAULT '',
    updated_at TEXT,
    PRIMARY KEY (date, project)
);

CREATE TABLE IF NOT EXISTS project_meta (
    project TEXT PRIMARY KEY,
    display_name TEXT,
    tracked_metrics TEXT DEFAULT '[]',     -- JSON array of metric names
    created_at TEXT,
    updated_at TEXT
);
"""

PRICING = {
    "claude-opus-4-6": {"input": 15.0, "output": 75.0},
    "claude-sonnet-4-5": {"input": 3.0, "output": 15.0},
    "kimi-k2.5": {"input": 0.45, "output": 2.25},
    "minimax-m2.5": {"input": 0.30, "output": 1.20},
    "deepseek-r1": {"input": 0.55, "output": 2.19},
    "gemini-2.5-pro": {"input": 1.25, "output": 10.0},
}

# ── DB Helpers ──────────────────────────────────────────

def get_db():
    db = sqlite3.connect(str(DB_PATH))
    db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    db.executescript(SCHEMA)
    db.commit()
    db.close()
    print(f"✅ Database initialized at {DB_PATH}")

# ── Gateway Log Parsing ─────────────────────────────────

def parse_gateway_logs(date_str):
    """Parse gateway logs for a given date, return structured ops data."""
    log_pattern = f"/tmp/openclaw/openclaw-{date_str}.log"
    log_files = glob.glob(log_pattern)
    if not log_files:
        return None

    runs = {}
    errors = 0

    for log_file in log_files:
        with open(log_file) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                msg = entry.get("1", "")
                if not isinstance(msg, str):
                    continue

                ts = entry.get("_meta", {}).get("date", entry.get("time", ""))

                if "embedded run start:" in msg:
                    m = re.search(
                        r'runId=(\S+)\s+sessionId=(\S+)\s+provider=(\S+)\s+model=(\S+)\s+thinking=(\S+)\s+messageChannel=(\S+)',
                        msg
                    )
                    if m:
                        runs[m.group(1)] = {
                            "session_id": m.group(2),
                            "provider": m.group(3),
                            "model": m.group(4),
                            "thinking": m.group(5),
                            "channel": m.group(6),
                            "start_ts": ts,
                            "tools": [],
                        }

                elif "embedded run tool end:" in msg:
                    m = re.search(r'runId=(\S+)\s+tool=(\S+)', msg)
                    if m and m.group(1) in runs:
                        runs[m.group(1)]["tools"].append(m.group(2))

                elif "embedded run done:" in msg:
                    m = re.search(r'runId=(\S+)\s+sessionId=(\S+)\s+durationMs=(\d+)\s+aborted=(\S+)', msg)
                    if m and m.group(1) in runs:
                        run = runs[m.group(1)]
                        run["duration_ms"] = int(m.group(3))
                        run["aborted"] = m.group(4) == "true"
                        run["end_ts"] = ts

                elif "error" in msg.lower() or entry.get("level") in ("error", "50"):
                    errors += 1

    # Aggregate
    completed = {k: v for k, v in runs.items() if "duration_ms" in v}

    total_runs = len(completed)
    total_duration = sum(r["duration_ms"] for r in completed.values())
    sessions = set()
    by_model = defaultdict(int)
    by_task = defaultdict(int)
    by_tool = defaultdict(int)
    by_channel = defaultdict(int)
    cron_runs = 0
    subagent_spawns = 0
    total_input = 0
    total_output = 0
    total_cost = 0.0

    for r in completed.values():
        model_short = r["model"].split("/")[-1]
        by_model[model_short] += 1
        sessions.add(r["session_id"])
        by_channel[r["channel"]] += 1

        # Task classification
        tools = r.get("tools", [])
        for t in tools:
            by_tool[t] += 1
        if "sessions_spawn" in tools:
            subagent_spawns += 1
        if "cron" in tools:
            cron_runs += 1

        task = classify_task(tools)
        by_task[task] += 1

        # Token estimation
        dur = r["duration_ms"]
        tps = 50 if "opus" in model_short.lower() else 80 if "sonnet" in model_short.lower() else 60
        out_est = int((dur / 1000) * 0.6 * tps)
        in_est = out_est * 10
        total_input += in_est
        total_output += out_est

        # Cost
        for price_key, prices in PRICING.items():
            if price_key in model_short.lower():
                total_cost += (in_est / 1e6) * prices["input"] + (out_est / 1e6) * prices["output"]
                break

    return {
        "total_runs": total_runs,
        "total_duration_ms": total_duration,
        "input_tokens_est": total_input,
        "output_tokens_est": total_output,
        "cost_est_usd": round(total_cost, 4),
        "runs_by_model": dict(by_model),
        "runs_by_task": dict(by_task),
        "tools_used": dict(by_tool),
        "cron_runs": cron_runs,
        "subagent_spawns": subagent_spawns,
        "errors": errors,
        "channels": dict(by_channel),
        "unique_sessions": len(sessions),
    }

def classify_task(tools):
    if "web_search" in tools or "web_fetch" in tools:
        return "research"
    if "browser" in tools:
        return "browser"
    if "exec" in tools and any(t in tools for t in ["Read", "Write", "Edit"]):
        return "coding"
    if "exec" in tools:
        return "automation"
    if "sessions_spawn" in tools:
        return "orchestration"
    if "memory_search" in tools:
        return "memory"
    if "tts" in tools:
        return "voice"
    if not tools:
        return "chat"
    return "general"

# ── Commands ────────────────────────────────────────────

def cmd_log_ops(date_str=None):
    if not date_str:
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    data = parse_gateway_logs(date_str)
    if not data:
        print(f"No gateway logs for {date_str}")
        return

    db = get_db()
    now = datetime.now(timezone.utc).isoformat()
    db.execute("""
        INSERT INTO ops_daily (date, total_runs, total_duration_ms, input_tokens_est,
            output_tokens_est, cost_est_usd, runs_by_model, runs_by_task, tools_used,
            cron_runs, subagent_spawns, errors, channels, unique_sessions, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(date) DO UPDATE SET
            total_runs=excluded.total_runs,
            total_duration_ms=excluded.total_duration_ms,
            input_tokens_est=excluded.input_tokens_est,
            output_tokens_est=excluded.output_tokens_est,
            cost_est_usd=excluded.cost_est_usd,
            runs_by_model=excluded.runs_by_model,
            runs_by_task=excluded.runs_by_task,
            tools_used=excluded.tools_used,
            cron_runs=excluded.cron_runs,
            subagent_spawns=excluded.subagent_spawns,
            errors=excluded.errors,
            channels=excluded.channels,
            unique_sessions=excluded.unique_sessions,
            updated_at=excluded.updated_at
    """, (
        date_str, data["total_runs"], data["total_duration_ms"],
        data["input_tokens_est"], data["output_tokens_est"],
        data["cost_est_usd"], json.dumps(data["runs_by_model"]),
        json.dumps(data["runs_by_task"]), json.dumps(data["tools_used"]),
        data["cron_runs"], data["subagent_spawns"], data["errors"],
        json.dumps(data["channels"]), data["unique_sessions"], now
    ))
    db.commit()
    db.close()
    print(f"✅ Ops logged for {date_str}: {data['total_runs']} runs, ~${data['cost_est_usd']}")

def cmd_log_project(project, date_str=None, **metrics):
    if not date_str:
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    db = get_db()
    now = datetime.now(timezone.utc).isoformat()

    # Get existing metrics to merge
    row = db.execute("SELECT metrics FROM project_daily WHERE date=? AND project=?",
                     (date_str, project)).fetchone()
    existing = json.loads(row["metrics"]) if row else {}
    existing.update(metrics)

    db.execute("""
        INSERT INTO project_daily (date, project, metrics, updated_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(date, project) DO UPDATE SET
            metrics=excluded.metrics, updated_at=excluded.updated_at
    """, (date_str, project, json.dumps(existing), now))

    # Upsert project_meta
    tracked = list(set(list(existing.keys())))
    db.execute("""
        INSERT INTO project_meta (project, tracked_metrics, created_at, updated_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(project) DO UPDATE SET
            tracked_metrics=excluded.tracked_metrics, updated_at=excluded.updated_at
    """, (project, json.dumps(tracked), now, now))

    db.commit()
    db.close()
    print(f"✅ {project} logged for {date_str}: {existing}")

def cmd_report(period="today"):
    now = datetime.now(timezone.utc)
    if period == "today":
        start = end = now.strftime("%Y-%m-%d")
    elif period == "yesterday":
        d = now - timedelta(days=1)
        start = end = d.strftime("%Y-%m-%d")
    elif period == "week":
        start = (now - timedelta(days=7)).strftime("%Y-%m-%d")
        end = now.strftime("%Y-%m-%d")
    elif period == "month":
        start = (now - timedelta(days=30)).strftime("%Y-%m-%d")
        end = now.strftime("%Y-%m-%d")
    elif period == "all":
        start = "2000-01-01"
        end = "2099-12-31"
    else:
        start = end = period

    db = get_db()

    # Ops
    ops_rows = db.execute(
        "SELECT * FROM ops_daily WHERE date BETWEEN ? AND ? ORDER BY date",
        (start, end)
    ).fetchall()

    print(f"\n{'='*60}")
    print(f" 📊 Daily Stats Report — {start}" + (f" to {end}" if start != end else ""))
    print(f"{'='*60}")

    if ops_rows:
        print(f"\n 🤖 OPS STATS")
        print(f" {'Date':<12} {'Runs':>5} {'Cost':>8} {'Sessions':>8} {'Crons':>5} {'Spawns':>6} {'Errors':>6}")
        print(f" {'-'*12} {'-'*5} {'-'*8} {'-'*8} {'-'*5} {'-'*6} {'-'*6}")
        totals = {"runs": 0, "cost": 0, "sessions": 0, "crons": 0, "spawns": 0, "errors": 0}
        for r in ops_rows:
            print(f" {r['date']:<12} {r['total_runs']:>5} ${r['cost_est_usd']:>6.2f} {r['unique_sessions']:>8} {r['cron_runs']:>5} {r['subagent_spawns']:>6} {r['errors']:>6}")
            totals["runs"] += r["total_runs"]
            totals["cost"] += r["cost_est_usd"]
            totals["sessions"] += r["unique_sessions"]
            totals["crons"] += r["cron_runs"]
            totals["spawns"] += r["subagent_spawns"]
            totals["errors"] += r["errors"]
        if len(ops_rows) > 1:
            print(f" {'TOTAL':<12} {totals['runs']:>5} ${totals['cost']:>6.2f} {totals['sessions']:>8} {totals['crons']:>5} {totals['spawns']:>6} {totals['errors']:>6}")

        # Model breakdown for latest day
        latest = ops_rows[-1]
        models = json.loads(latest["runs_by_model"])
        if models:
            print(f"\n Model breakdown ({latest['date']}):")
            for m, c in sorted(models.items(), key=lambda x: -x[1]):
                print(f"   {m}: {c} runs")
    else:
        print("\n No ops data for this period.")

    # Projects
    proj_rows = db.execute(
        "SELECT * FROM project_daily WHERE date BETWEEN ? AND ? ORDER BY date, project",
        (start, end)
    ).fetchall()

    if proj_rows:
        print(f"\n 📦 PROJECT STATS")
        by_project = defaultdict(list)
        for r in proj_rows:
            by_project[r["project"]].append(r)

        for proj, rows in sorted(by_project.items()):
            print(f"\n  [{proj}]")
            for r in rows:
                metrics = json.loads(r["metrics"])
                metrics_str = " | ".join(f"{k}={v}" for k, v in metrics.items())
                print(f"    {r['date']}: {metrics_str}")
    else:
        print("\n No project data for this period.")

    db.close()
    print()

def cmd_project_report(project, days=30):
    end = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    start = (datetime.now(timezone.utc) - timedelta(days=int(days))).strftime("%Y-%m-%d")

    db = get_db()
    rows = db.execute(
        "SELECT * FROM project_daily WHERE project=? AND date BETWEEN ? AND ? ORDER BY date",
        (project, start, end)
    ).fetchall()

    print(f"\n {'='*60}")
    print(f" 📦 {project} — Last {days} days")
    print(f" {'='*60}")

    if not rows:
        print(" No data.")
        db.close()
        return

    # Collect all metric keys
    all_keys = set()
    for r in rows:
        all_keys.update(json.loads(r["metrics"]).keys())

    for r in rows:
        metrics = json.loads(r["metrics"])
        metrics_str = " | ".join(f"{k}={metrics.get(k, '-')}" for k in sorted(all_keys))
        print(f"  {r['date']}: {metrics_str}")

    # Trends (first vs last)
    if len(rows) >= 2:
        first_m = json.loads(rows[0]["metrics"])
        last_m = json.loads(rows[-1]["metrics"])
        print(f"\n  Trends ({rows[0]['date']} → {rows[-1]['date']}):")
        for k in sorted(all_keys):
            try:
                v1 = float(first_m.get(k, 0))
                v2 = float(last_m.get(k, 0))
                if v1 > 0:
                    pct = ((v2 - v1) / v1) * 100
                    arrow = "📈" if pct > 0 else "📉" if pct < 0 else "➡️"
                    print(f"    {arrow} {k}: {v1} → {v2} ({pct:+.1f}%)")
            except (ValueError, TypeError):
                pass

    db.close()
    print()

# ── CLI ─────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 daily_stats.py init")
        print("  python3 daily_stats.py log-ops [date]")
        print("  python3 daily_stats.py log-project <name> [date] key=val ...")
        print("  python3 daily_stats.py report [today|week|month|all|YYYY-MM-DD]")
        print("  python3 daily_stats.py project-report <name> [days]")
        return

    cmd = sys.argv[1]

    if cmd == "init":
        init_db()
    elif cmd == "log-ops":
        date = sys.argv[2] if len(sys.argv) > 2 else None
        cmd_log_ops(date)
    elif cmd == "log-project":
        if len(sys.argv) < 3:
            print("Need project name")
            return
        project = sys.argv[2]
        # Check if arg3 is a date or key=val
        date = None
        kv_start = 3
        if len(sys.argv) > 3 and re.match(r'\d{4}-\d{2}-\d{2}', sys.argv[3]):
            date = sys.argv[3]
            kv_start = 4
        metrics = {}
        for arg in sys.argv[kv_start:]:
            if "=" in arg:
                k, v = arg.split("=", 1)
                # Try to parse as number
                try:
                    v = int(v)
                except ValueError:
                    try:
                        v = float(v)
                    except ValueError:
                        pass
                metrics[k] = v
        cmd_log_project(project, date, **metrics)
    elif cmd == "report":
        period = sys.argv[2] if len(sys.argv) > 2 else "today"
        cmd_report(period)
    elif cmd == "project-report":
        project = sys.argv[2] if len(sys.argv) > 2 else "all"
        days = sys.argv[3] if len(sys.argv) > 3 else 30
        cmd_project_report(project, days)
    else:
        print(f"Unknown command: {cmd}")

if __name__ == "__main__":
    main()
