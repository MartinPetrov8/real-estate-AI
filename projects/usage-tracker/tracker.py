#!/usr/bin/env python3
"""
Model Usage Tracker for OpenClaw
Parses gateway logs, tracks API calls, estimates costs.
Stores in JSONL, generates reports.
"""

import json
import glob
import re
import os
import sys
from datetime import datetime, timedelta, timezone
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
CONFIG_PATH = SCRIPT_DIR / "config.json"
LOG_DIR = SCRIPT_DIR / "logs"

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def normalize_model(provider, model):
    """Normalize to provider/model format."""
    if "/" in model:
        return f"{provider}/{model}" if provider and provider not in model else model
    return f"{provider}/{model}"

def parse_gateway_logs(log_path):
    """Parse an OpenClaw gateway log file and extract run events."""
    runs = {}  # runId -> run data
    
    with open(log_path) as f:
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
            
            # Run start
            if "embedded run start:" in msg:
                m = re.search(
                    r'runId=(\S+)\s+sessionId=(\S+)\s+provider=(\S+)\s+model=(\S+)\s+thinking=(\S+)\s+messageChannel=(\S+)',
                    msg
                )
                if m:
                    run_id = m.group(1)
                    runs[run_id] = {
                        "run_id": run_id,
                        "session_id": m.group(2),
                        "provider": m.group(3),
                        "model": m.group(4),
                        "thinking": m.group(5),
                        "channel": m.group(6),
                        "start_ts": ts,
                        "tools_used": [],
                    }
            
            # Tool usage
            elif "embedded run tool end:" in msg:
                m = re.search(r'runId=(\S+)\s+tool=(\S+)', msg)
                if m and m.group(1) in runs:
                    runs[m.group(1)]["tools_used"].append(m.group(2))
            
            # Run done
            elif "embedded run done:" in msg:
                m = re.search(r'runId=(\S+)\s+sessionId=(\S+)\s+durationMs=(\d+)\s+aborted=(\S+)', msg)
                if m and m.group(1) in runs:
                    run = runs[m.group(1)]
                    run["duration_ms"] = int(m.group(3))
                    run["aborted"] = m.group(4) == "true"
                    run["end_ts"] = ts
            
            # Prompt end (has session context)
            elif "embedded run prompt end:" in msg:
                m = re.search(r'runId=(\S+)\s+sessionId=(\S+)\s+durationMs=(\d+)', msg)
                if m and m.group(1) in runs:
                    runs[m.group(1)]["prompt_duration_ms"] = int(m.group(3))
    
    return runs

def classify_session(session_id, run_data):
    """Classify the task type from session/tool context."""
    tools = run_data.get("tools_used", [])
    channel = run_data.get("channel", "")
    
    if "web_search" in tools or "web_fetch" in tools:
        return "research"
    if "browser" in tools:
        return "browser"
    if "exec" in tools and any(t in tools for t in ["Read", "Write", "Edit"]):
        return "coding"
    if "exec" in tools:
        return "automation"
    if "cron" in tools:
        return "scheduling"
    if "memory_search" in tools or "memory_get" in tools:
        return "memory"
    if "tts" in tools:
        return "voice"
    if "image" in tools:
        return "vision"
    if "sessions_spawn" in tools:
        return "orchestration"
    if len(tools) == 0:
        return "chat"
    return "general"

def estimate_tokens_from_duration(duration_ms, model):
    """Rough token estimate from API call duration.
    Very approximate - meant as fallback when no token data available.
    Anthropic Opus: ~50 tokens/sec output, ~5000 tokens/sec input
    """
    if not duration_ms or duration_ms < 100:
        return {"input_tokens_est": 0, "output_tokens_est": 0}
    
    secs = duration_ms / 1000
    # Rough heuristic: most time is output generation
    # Assume ~60% of time is output, ~40% is input processing + overhead
    if "opus" in model.lower():
        output_tps = 50
    elif "sonnet" in model.lower():
        output_tps = 80
    elif "haiku" in model.lower():
        output_tps = 150
    elif "kimi" in model.lower() or "minimax" in model.lower():
        output_tps = 60
    else:
        output_tps = 60
    
    output_est = int(secs * 0.6 * output_tps)
    input_est = output_est * 10  # typical input:output ratio
    
    return {"input_tokens_est": input_est, "output_tokens_est": output_est}

def calculate_cost(model_key, input_tokens, output_tokens, config):
    """Calculate cost in USD for given token counts."""
    pricing = config.get("pricing", {})
    
    # Try exact match first, then partial
    price = pricing.get(model_key)
    if not price:
        for key, val in pricing.items():
            if model_key.split("/")[-1] in key:
                price = val
                break
    
    if not price:
        return None
    
    input_cost = (input_tokens / 1_000_000) * price.get("input", 0)
    output_cost = (output_tokens / 1_000_000) * price.get("output", 0)
    return round(input_cost + output_cost, 6)

def scan_and_log(date_str=None):
    """Scan gateway logs for a date and write JSONL usage log."""
    config = load_config()
    
    if date_str is None:
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    log_pattern = f"/tmp/openclaw/openclaw-{date_str}.log"
    log_files = glob.glob(log_pattern)
    
    if not log_files:
        print(f"No gateway logs found for {date_str}")
        return []
    
    all_entries = []
    
    for log_file in log_files:
        runs = parse_gateway_logs(log_file)
        
        for run_id, run in runs.items():
            if "end_ts" not in run and "duration_ms" not in run:
                continue  # Incomplete run
            
            model_key = normalize_model(run["provider"], run["model"])
            task_type = classify_session(run["session_id"], run)
            tokens = estimate_tokens_from_duration(run.get("duration_ms", 0), run["model"])
            cost = calculate_cost(model_key, tokens["input_tokens_est"], tokens["output_tokens_est"], config)
            
            entry = {
                "timestamp": run.get("start_ts", ""),
                "run_id": run_id,
                "provider": run["provider"],
                "model": run["model"],
                "model_key": model_key,
                "session_id": run["session_id"],
                "channel": run.get("channel", ""),
                "thinking": run.get("thinking", ""),
                "task_type": task_type,
                "tools_used": run.get("tools_used", []),
                "duration_ms": run.get("duration_ms", 0),
                "prompt_duration_ms": run.get("prompt_duration_ms", 0),
                "input_tokens_est": tokens["input_tokens_est"],
                "output_tokens_est": tokens["output_tokens_est"],
                "cost_est_usd": cost,
                "aborted": run.get("aborted", False),
            }
            all_entries.append(entry)
    
    # Write JSONL
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    output_file = LOG_DIR / f"usage-{date_str}.jsonl"
    with open(output_file, "w") as f:
        for entry in sorted(all_entries, key=lambda x: x["timestamp"]):
            f.write(json.dumps(entry) + "\n")
    
    print(f"Logged {len(all_entries)} runs to {output_file}")
    return all_entries

def load_usage_logs(start_date=None, end_date=None):
    """Load JSONL usage logs for a date range."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entries = []
    
    for f in sorted(LOG_DIR.glob("usage-*.jsonl")):
        date_str = f.stem.replace("usage-", "")
        if start_date and date_str < start_date:
            continue
        if end_date and date_str > end_date:
            continue
        with open(f) as fh:
            for line in fh:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    
    return entries

def generate_report(entries, title="Usage Report", group_by=None):
    """Generate a cost report from usage entries."""
    if not entries:
        print(f"\n{'='*60}")
        print(f" {title}")
        print(f"{'='*60}")
        print("No usage data found.")
        return
    
    total_cost = sum(e.get("cost_est_usd", 0) or 0 for e in entries)
    total_runs = len(entries)
    total_input = sum(e.get("input_tokens_est", 0) for e in entries)
    total_output = sum(e.get("output_tokens_est", 0) for e in entries)
    total_duration = sum(e.get("duration_ms", 0) for e in entries)
    
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")
    print(f" Total runs:     {total_runs:,}")
    print(f" Total input:    ~{total_input:,} tokens")
    print(f" Total output:   ~{total_output:,} tokens")
    print(f" Total duration: {total_duration/1000:.1f}s ({total_duration/60000:.1f}min)")
    print(f" Total cost:     ~${total_cost:.4f}")
    print()
    
    # By model
    by_model = defaultdict(lambda: {"runs": 0, "cost": 0, "input": 0, "output": 0, "duration": 0})
    for e in entries:
        key = e.get("model_key", e.get("model", "unknown"))
        by_model[key]["runs"] += 1
        by_model[key]["cost"] += e.get("cost_est_usd", 0) or 0
        by_model[key]["input"] += e.get("input_tokens_est", 0)
        by_model[key]["output"] += e.get("output_tokens_est", 0)
        by_model[key]["duration"] += e.get("duration_ms", 0)
    
    print(f" {'Model':<45} {'Runs':>5} {'Cost':>10} {'Out Tokens':>12}")
    print(f" {'-'*45} {'-'*5} {'-'*10} {'-'*12}")
    for model, stats in sorted(by_model.items(), key=lambda x: -x[1]["cost"]):
        print(f" {model:<45} {stats['runs']:>5} ${stats['cost']:>8.4f} ~{stats['output']:>10,}")
    print()
    
    # By task type
    by_task = defaultdict(lambda: {"runs": 0, "cost": 0})
    for e in entries:
        task = e.get("task_type", "unknown")
        by_task[task]["runs"] += 1
        by_task[task]["cost"] += e.get("cost_est_usd", 0) or 0
    
    print(f" {'Task Type':<20} {'Runs':>5} {'Cost':>10}")
    print(f" {'-'*20} {'-'*5} {'-'*10}")
    for task, stats in sorted(by_task.items(), key=lambda x: -x[1]["cost"]):
        print(f" {task:<20} {stats['runs']:>5} ${stats['cost']:>8.4f}")
    print()

def cmd_scan(args):
    """Scan gateway logs and create usage JSONL."""
    date = args[0] if args else None
    entries = scan_and_log(date)
    if entries:
        generate_report(entries, f"Scan Results ({date or 'today'})")

def cmd_report(args):
    """Generate a report for a time period."""
    period = args[0] if args else "today"
    now = datetime.now(timezone.utc)
    
    if period == "today":
        start = end = now.strftime("%Y-%m-%d")
        title = f"Daily Report — {start}"
    elif period == "yesterday":
        d = now - timedelta(days=1)
        start = end = d.strftime("%Y-%m-%d")
        title = f"Daily Report — {start}"
    elif period == "week":
        start = (now - timedelta(days=7)).strftime("%Y-%m-%d")
        end = now.strftime("%Y-%m-%d")
        title = f"Weekly Report — {start} to {end}"
    elif period == "month":
        start = (now - timedelta(days=30)).strftime("%Y-%m-%d")
        end = now.strftime("%Y-%m-%d")
        title = f"Monthly Report — {start} to {end}"
    else:
        # Assume it's a date
        start = end = period
        title = f"Report for {period}"
    
    entries = load_usage_logs(start, end)
    
    # Filter by model if specified
    model_filter = None
    task_filter = None
    for i, a in enumerate(args[1:], 1):
        if a.startswith("--model="):
            model_filter = a.split("=", 1)[1]
        elif a.startswith("--task="):
            task_filter = a.split("=", 1)[1]
    
    if model_filter:
        entries = [e for e in entries if model_filter.lower() in e.get("model_key", "").lower()]
        title += f" [model: {model_filter}]"
    if task_filter:
        entries = [e for e in entries if e.get("task_type") == task_filter]
        title += f" [task: {task_filter}]"
    
    generate_report(entries, title)

def cmd_scan_all(args):
    """Scan all available gateway logs."""
    log_files = sorted(glob.glob("/tmp/openclaw/openclaw-*.log"))
    total = 0
    for lf in log_files:
        date_str = lf.split("openclaw-")[1].replace(".log", "")
        entries = scan_and_log(date_str)
        total += len(entries)
    print(f"\nTotal: {total} runs across {len(log_files)} log files")

def cmd_summary(args):
    """Quick cost summary."""
    entries = load_usage_logs()
    if not entries:
        print("No usage data. Run: python3 tracker.py scan")
        return
    
    total_cost = sum(e.get("cost_est_usd", 0) or 0 for e in entries)
    total_runs = len(entries)
    
    # Group by date
    by_date = defaultdict(float)
    for e in entries:
        date = e.get("timestamp", "")[:10]
        by_date[date] += e.get("cost_est_usd", 0) or 0
    
    print(f"\n All-time: {total_runs} runs, ~${total_cost:.4f}")
    print(f"\n Daily breakdown:")
    for date in sorted(by_date.keys()):
        print(f"   {date}: ~${by_date[date]:.4f}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 tracker.py <command> [args]")
        print("Commands:")
        print("  scan [date]        Scan gateway logs (default: today)")
        print("  scan-all           Scan all available gateway logs")
        print("  report today       Daily report")
        print("  report week        Weekly report")
        print("  report month       Monthly report")
        print("  report <date>      Report for specific date")
        print("    --model=<name>   Filter by model")
        print("    --task=<type>    Filter by task type")
        print("  summary            Quick cost summary")
        return
    
    cmd = sys.argv[1]
    args = sys.argv[2:]
    
    commands = {
        "scan": cmd_scan,
        "scan-all": cmd_scan_all,
        "report": cmd_report,
        "summary": cmd_summary,
    }
    
    if cmd in commands:
        commands[cmd](args)
    else:
        print(f"Unknown command: {cmd}")

if __name__ == "__main__":
    main()
