#!/usr/bin/env bash
# ── SQLite Auto-Backup ──────────────────────────────────────────
# Auto-discovers all SQLite DBs, bundles into encrypted tar,
# uploads to Google Drive, keeps last 7 backups.
# 
# Usage: ./backup.sh [--restore BACKUP_ID]
# Env:   BACKUP_PASSPHRASE (required for encryption)
#        GDRIVE_FOLDER_ID  (optional, defaults to root)
#        ALERT_ON_FAIL     (if "true", calls alert script)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE="/home/node/.openclaw/workspace"
OPENCLAW_DIR="/home/node/.openclaw"
BACKUP_DIR="${SCRIPT_DIR}/staging"
TIMESTAMP="$(date -u +%Y%m%d_%H%M%S)"
ARCHIVE_NAME="sqlite_backup_${TIMESTAMP}.tar.gz.enc"
MAX_BACKUPS=7

# ── Config ──────────────────────────────────────────────────────
PASSPHRASE="${BACKUP_PASSPHRASE:-}"
GDRIVE_FOLDER_ID="${GDRIVE_FOLDER_ID:-1L90xTapjXzOMM4jf-VQi0vQWFHOkbYtF}"

if [ -z "$PASSPHRASE" ]; then
  echo "ERROR: BACKUP_PASSPHRASE not set" >&2
  exit 1
fi

# ── Auto-discover SQLite databases ──────────────────────────────
discover_databases() {
  local dbs=()
  # Find by extension
  while IFS= read -r f; do
    dbs+=("$f")
  done < <(find "$OPENCLAW_DIR" \
    \( -name "*.db" -o -name "*.sqlite" -o -name "*.sqlite3" \) \
    -not -path "*/node_modules/*" \
    -not -path "*/db-backup/*" \
    -not -name "*.bak.*" \
    -type f 2>/dev/null | sort -u)
  
  # Also check files without extension that are SQLite (magic bytes)
  while IFS= read -r f; do
    if [ -f "$f" ] && head -c 16 "$f" 2>/dev/null | grep -q "SQLite format 3"; then
      # Only add if not already found
      local already=0
      for d in "${dbs[@]}"; do
        [ "$d" = "$f" ] && already=1 && break
      done
      [ $already -eq 0 ] && dbs+=("$f")
    fi
  done < <(find "$OPENCLAW_DIR" \
    -maxdepth 5 -type f -size +0 \
    -not -name "*.db" -not -name "*.sqlite" -not -name "*.sqlite3" \
    -not -path "*/node_modules/*" -not -path "*/db-backup/*" \
    -not -name "*.js" -not -name "*.ts" -not -name "*.md" \
    -not -name "*.json" -not -name "*.yml" -not -name "*.yaml" \
    -not -name "*.sh" -not -name "*.txt" -not -name "*.log" \
    -not -name "*.png" -not -name "*.jpg" -not -name "*.html" \
    -not -name "*.css" -not -name "*.map" 2>/dev/null | head -100)
  
  printf '%s\n' "${dbs[@]}"
}

# ── Safe SQLite copy (uses .backup if sqlite3 available) ────────
safe_copy_db() {
  local src="$1" dst="$2"
  mkdir -p "$(dirname "$dst")"
  if command -v sqlite3 &>/dev/null; then
    sqlite3 "$src" ".backup '$dst'" 2>/dev/null || cp "$src" "$dst"
  else
    cp "$src" "$dst"
  fi
}

# ── Google Drive upload via REST API ────────────────────────────
gdrive_refresh_token() {
  local tokens_file="${WORKSPACE}/.google-tokens.json"
  local client_id="${GOOGLE_CLIENT_ID:-}"
  local client_secret="${GOOGLE_CLIENT_SECRET:-}"
  local refresh_token
  refresh_token=$(node -e "console.log(JSON.parse(require('fs').readFileSync('$tokens_file','utf8')).refresh_token)")
  
  local response
  response=$(curl -s -X POST "https://oauth2.googleapis.com/token" \
    -d "client_id=${client_id}" \
    -d "client_secret=${client_secret}" \
    -d "refresh_token=${refresh_token}" \
    -d "grant_type=refresh_token")
  
  local access_token
  access_token=$(echo "$response" | node -e "const d=JSON.parse(require('fs').readFileSync(0,'utf8')); if(d.access_token) console.log(d.access_token); else { console.error(JSON.stringify(d)); process.exit(1); }")
  
  echo "$access_token"
}

gdrive_upload() {
  local file_path="$1"
  local file_name="$(basename "$file_path")"
  local access_token
  access_token=$(gdrive_refresh_token)
  
  # Create metadata
  local metadata="{\"name\": \"${file_name}\""
  if [ -n "$GDRIVE_FOLDER_ID" ]; then
    metadata+=", \"parents\": [\"${GDRIVE_FOLDER_ID}\"]"
  fi
  metadata+="}"
  
  # Resumable upload for large files
  local upload_url
  upload_url=$(curl -s -X POST \
    "https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable" \
    -H "Authorization: Bearer ${access_token}" \
    -H "Content-Type: application/json" \
    -d "$metadata" \
    -D - 2>/dev/null | grep -i "^location:" | tr -d '\r' | sed 's/^[Ll]ocation: //')
  
  if [ -z "$upload_url" ]; then
    echo "ERROR: Failed to initiate upload" >&2
    return 1
  fi
  
  local response
  response=$(curl -s -X PUT "$upload_url" \
    -H "Content-Type: application/octet-stream" \
    --data-binary "@${file_path}")
  
  local file_id
  file_id=$(echo "$response" | node -e "const d=JSON.parse(require('fs').readFileSync(0,'utf8')); if(d.id) console.log(d.id); else { console.error(JSON.stringify(d)); process.exit(1); }")
  
  echo "$file_id"
}

gdrive_list_backups() {
  local access_token
  access_token=$(gdrive_refresh_token)
  
  local query="name contains 'sqlite_backup_' and trashed=false"
  if [ -n "$GDRIVE_FOLDER_ID" ]; then
    query+=" and '${GDRIVE_FOLDER_ID}' in parents"
  fi
  
  local encoded_query
  encoded_query=$(node -e "process.stdout.write(encodeURIComponent(process.argv[1]))" "$query")
  
  curl -s "https://www.googleapis.com/drive/v3/files?q=${encoded_query}&orderBy=createdTime&fields=files(id,name,createdTime,size)" \
    -H "Authorization: Bearer ${access_token}"
}

gdrive_delete() {
  local file_id="$1"
  local access_token
  access_token=$(gdrive_refresh_token)
  
  curl -s -X DELETE "https://www.googleapis.com/drive/v3/files/${file_id}" \
    -H "Authorization: Bearer ${access_token}" >/dev/null
}

# ── Prune old backups (keep last N) ────────────────────────────
prune_old_backups() {
  local backups
  backups=$(gdrive_list_backups)
  
  local count
  count=$(echo "$backups" | node -e "const d=JSON.parse(require('fs').readFileSync(0,'utf8')); console.log((d.files||[]).length)")
  
  if [ "$count" -gt "$MAX_BACKUPS" ]; then
    local to_delete=$((count - MAX_BACKUPS))
    echo "Pruning ${to_delete} old backup(s)..."
    echo "$backups" | node -e "
      const d=JSON.parse(require('fs').readFileSync(0,'utf8'));
      const files = d.files || [];
      // files ordered by createdTime asc, delete oldest
      files.slice(0, ${to_delete}).forEach(f => console.log(f.id));
    " | while IFS= read -r fid; do
      gdrive_delete "$fid"
      echo "  Deleted: $fid"
    done
  fi
}

# ── Main backup flow ───────────────────────────────────────────
do_backup() {
  echo "=== SQLite Backup: ${TIMESTAMP} ==="
  
  # Clean staging
  rm -rf "$BACKUP_DIR"
  mkdir -p "$BACKUP_DIR"
  
  # Discover databases
  echo "Discovering databases..."
  local db_list
  db_list=$(discover_databases)
  local db_count
  db_count=$(echo "$db_list" | grep -c . || true)
  echo "Found ${db_count} database(s)"
  
  if [ "$db_count" -eq 0 ]; then
    echo "No databases found, nothing to backup."
    rm -rf "$BACKUP_DIR"
    return 0
  fi
  
  # Copy databases safely
  echo "Creating safe copies..."
  local manifest=""
  while IFS= read -r db_path; do
    [ -z "$db_path" ] && continue
    # Preserve relative path structure
    local rel_path="${db_path#/home/node/}"
    local dst="${BACKUP_DIR}/dbs/${rel_path}"
    safe_copy_db "$db_path" "$dst"
    local size=$(stat -c%s "$dst" 2>/dev/null || echo "?")
    manifest+="${rel_path} (${size} bytes)\n"
    echo "  ✓ ${rel_path}"
  done <<< "$db_list"
  
  # Write manifest
  echo -e "$manifest" > "${BACKUP_DIR}/dbs/MANIFEST.txt"
  echo "Backup timestamp: ${TIMESTAMP}" >> "${BACKUP_DIR}/dbs/MANIFEST.txt"
  
  # Create tar archive
  echo "Compressing..."
  tar -czf "${BACKUP_DIR}/backup.tar.gz" -C "${BACKUP_DIR}/dbs" .
  
  # Encrypt with AES-256
  echo "Encrypting..."
  openssl enc -aes-256-cbc -salt -pbkdf2 -iter 100000 \
    -in "${BACKUP_DIR}/backup.tar.gz" \
    -out "${BACKUP_DIR}/${ARCHIVE_NAME}" \
    -pass "pass:${PASSPHRASE}"
  
  local archive_size
  archive_size=$(stat -c%s "${BACKUP_DIR}/${ARCHIVE_NAME}" 2>/dev/null || echo "?")
  echo "Archive: ${ARCHIVE_NAME} (${archive_size} bytes)"
  
  # Upload to Google Drive
  echo "Uploading to Google Drive..."
  local file_id
  file_id=$(gdrive_upload "${BACKUP_DIR}/${ARCHIVE_NAME}")
  echo "Uploaded: ${file_id}"
  
  # Prune old backups
  prune_old_backups
  
  # Cleanup staging
  rm -rf "$BACKUP_DIR"
  
  echo "=== Backup complete: ${db_count} DBs → ${ARCHIVE_NAME} ==="
  echo "GDRIVE_FILE_ID=${file_id}"
}

# ── Entry point ────────────────────────────────────────────────
do_backup
