#!/usr/bin/env bash
# ── SQLite Backup Restore ───────────────────────────────────────
# Downloads a backup from Google Drive and restores all databases.
#
# Usage:
#   ./restore.sh                    # List available backups
#   ./restore.sh <GDRIVE_FILE_ID>   # Restore specific backup
#   ./restore.sh latest             # Restore most recent backup
#   ./restore.sh --dry-run <ID>     # Show what would be restored
#
# Env: BACKUP_PASSPHRASE (required for decryption)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE="/home/node/.openclaw/workspace"
RESTORE_DIR="${SCRIPT_DIR}/restore_staging"
PASSPHRASE="${BACKUP_PASSPHRASE:-}"
DRY_RUN=0

if [ -z "$PASSPHRASE" ]; then
  echo "ERROR: BACKUP_PASSPHRASE not set" >&2
  exit 1
fi

# ── Google Drive helpers (same as backup.sh) ────────────────────
gdrive_refresh_token() {
  local tokens_file="${WORKSPACE}/.google-tokens.json"
  local client_id="${GOOGLE_CLIENT_ID:-}"
  local client_secret="${GOOGLE_CLIENT_SECRET:-}"
  local refresh_token
  refresh_token=$(node -e "console.log(JSON.parse(require('fs').readFileSync('$tokens_file','utf8')).refresh_token)")
  
  curl -s -X POST "https://oauth2.googleapis.com/token" \
    -d "client_id=${client_id}" \
    -d "client_secret=${client_secret}" \
    -d "refresh_token=${refresh_token}" \
    -d "grant_type=refresh_token" | \
    node -e "const d=JSON.parse(require('fs').readFileSync(0,'utf8')); if(d.access_token) console.log(d.access_token); else { console.error(JSON.stringify(d)); process.exit(1); }"
}

gdrive_list_backups() {
  local access_token
  access_token=$(gdrive_refresh_token)
  local folder_id="${GDRIVE_FOLDER_ID:-1L90xTapjXzOMM4jf-VQi0vQWFHOkbYtF}"
  
  local query="name contains 'sqlite_backup_' and trashed=false"
  [ -n "$folder_id" ] && query+=" and '${folder_id}' in parents"
  
  local encoded_query
  encoded_query=$(node -e "process.stdout.write(encodeURIComponent(process.argv[1]))" "$query")
  
  curl -s "https://www.googleapis.com/drive/v3/files?q=${encoded_query}&orderBy=createdTime%20desc&fields=files(id,name,createdTime,size)" \
    -H "Authorization: Bearer ${access_token}"
}

gdrive_download() {
  local file_id="$1" dst="$2"
  local access_token
  access_token=$(gdrive_refresh_token)
  
  curl -s -L "https://www.googleapis.com/drive/v3/files/${file_id}?alt=media" \
    -H "Authorization: Bearer ${access_token}" \
    -o "$dst"
}

# ── List backups ────────────────────────────────────────────────
list_backups() {
  echo "=== Available Backups ==="
  local backups
  backups=$(gdrive_list_backups)
  
  echo "$backups" | node -e "
    const d = JSON.parse(require('fs').readFileSync(0, 'utf8'));
    const files = d.files || [];
    if (!files.length) { console.log('No backups found.'); process.exit(0); }
    files.forEach((f, i) => {
      const size = f.size ? (parseInt(f.size)/1024).toFixed(1)+'KB' : '?';
      const date = new Date(f.createdTime).toISOString().replace('T',' ').slice(0,19);
      console.log(\`  [\${i+1}] \${f.name}  (\${size})  \${date}  ID: \${f.id}\`);
    });
    console.log(\"\nUsage: ./restore.sh <GDRIVE_FILE_ID>\");
    console.log(\"       ./restore.sh latest\");
  "
}

# ── Restore ─────────────────────────────────────────────────────
do_restore() {
  local file_id="$1"
  
  # Handle "latest"
  if [ "$file_id" = "latest" ]; then
    echo "Finding latest backup..."
    file_id=$(gdrive_list_backups | node -e "
      const d = JSON.parse(require('fs').readFileSync(0, 'utf8'));
      const files = d.files || [];
      if (!files.length) { console.error('No backups found'); process.exit(1); }
      console.log(files[0].id);
    ")
    echo "Latest: ${file_id}"
  fi
  
  rm -rf "$RESTORE_DIR"
  mkdir -p "$RESTORE_DIR"
  
  # Download
  echo "Downloading backup..."
  gdrive_download "$file_id" "${RESTORE_DIR}/backup.enc"
  
  # Decrypt
  echo "Decrypting..."
  openssl enc -d -aes-256-cbc -pbkdf2 -iter 100000 \
    -in "${RESTORE_DIR}/backup.enc" \
    -out "${RESTORE_DIR}/backup.tar.gz" \
    -pass "pass:${PASSPHRASE}"
  
  # Extract
  echo "Extracting..."
  mkdir -p "${RESTORE_DIR}/dbs"
  tar -xzf "${RESTORE_DIR}/backup.tar.gz" -C "${RESTORE_DIR}/dbs"
  
  # Show manifest
  if [ -f "${RESTORE_DIR}/dbs/MANIFEST.txt" ]; then
    echo ""
    echo "=== Backup Contents ==="
    cat "${RESTORE_DIR}/dbs/MANIFEST.txt"
    echo ""
  fi
  
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "=== DRY RUN — no files restored ==="
    echo "Extracted to: ${RESTORE_DIR}/dbs/"
    echo "Review files, then run without --dry-run to restore."
    return 0
  fi
  
  # Restore each database
  echo "=== Restoring databases ==="
  find "${RESTORE_DIR}/dbs" -type f \( -name "*.db" -o -name "*.sqlite" -o -name "*.sqlite3" \) | while IFS= read -r restored_db; do
    local rel_path="${restored_db#${RESTORE_DIR}/dbs/}"
    local target="/home/node/${rel_path}"
    
    if [ -f "$target" ]; then
      # Backup current before overwriting
      cp "$target" "${target}.pre-restore.bak"
      echo "  ↻ ${rel_path} (existing backed up to .pre-restore.bak)"
    else
      mkdir -p "$(dirname "$target")"
      echo "  + ${rel_path} (new)"
    fi
    
    cp "$restored_db" "$target"
  done
  
  # Cleanup
  rm -rf "$RESTORE_DIR"
  echo ""
  echo "=== Restore complete ==="
  echo "Pre-restore backups saved as .pre-restore.bak alongside each file."
}

# ── CLI ─────────────────────────────────────────────────────────
case "${1:-}" in
  "")
    list_backups
    ;;
  --dry-run)
    DRY_RUN=1
    do_restore "${2:?Missing backup ID}"
    ;;
  *)
    do_restore "$1"
    ;;
esac
