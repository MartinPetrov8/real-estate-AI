#!/bin/bash
# Daily usage scan - run via cron
cd /home/node/.openclaw/workspace/projects/usage-tracker
python3 tracker.py scan
python3 tracker.py report today
