/**
 * Cleanup orphan cron/run sessions from sessions.json
 * Keeps non-cron sessions and cron sessions < 24h old
 */
const fs = require('fs');
const path = require('path');

const SESSIONS_PATH = '/home/node/.openclaw/agents/main/sessions/sessions.json';
const MAX_AGE_MS = 24 * 60 * 60 * 1000;
const CRON_RUN_PATTERN = /:cron:|:run:/;

const sessions = JSON.parse(fs.readFileSync(SESSIONS_PATH, 'utf8'));
const toKeep = {};
let deleted = 0;

for (const [key, entry] of Object.entries(sessions)) {
  const isCronRun = CRON_RUN_PATTERN.test(key);
  const isOld = (entry.updatedAtMs || 0) < Date.now() - MAX_AGE_MS;

  if (isCronRun && isOld) {
    deleted++;
  } else {
    toKeep[key] = entry;
  }
}

fs.writeFileSync(SESSIONS_PATH, JSON.stringify(toKeep, null, 2));

const sizeMB = (fs.statSync(SESSIONS_PATH).size / 1024 / 1024).toFixed(2);
console.log(`Cleaned ${deleted} orphan sessions. ${Object.keys(toKeep).length} remaining. File: ${sizeMB}MB`);
