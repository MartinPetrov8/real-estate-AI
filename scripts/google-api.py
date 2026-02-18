#!/usr/bin/env python3
"""
Google Workspace API wrapper for OpenClaw.
Uses own OAuth credentials (no 3rd party proxy).

Usage:
    python3 google-api.py drive list [query]
    python3 google-api.py drive search "budget 2026"
    python3 google-api.py drive get <fileId>
    python3 google-api.py drive download <fileId> <localPath>
    python3 google-api.py drive mkdir "Folder Name" [parentId]
    python3 google-api.py drive upload <localPath> [parentId]
    
    python3 google-api.py gmail list [query] [maxResults]
    python3 google-api.py gmail get <messageId>
    python3 google-api.py gmail unread [maxResults]
    
    python3 google-api.py calendar list [timeMin] [timeMax]
    python3 google-api.py calendar today
    python3 google-api.py calendar week
    python3 google-api.py calendar create "summary" "start" "end" [description]
    
    python3 google-api.py docs get <documentId>
    python3 google-api.py docs create "title" [folderId]
    
    python3 google-api.py sheets get <spreadsheetId> [range]
    python3 google-api.py sheets values <spreadsheetId> <range>
"""
import os
import sys
import json
import urllib.request
import urllib.parse
import base64
from datetime import datetime, timedelta, timezone

# Import oauth helper
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
oauth = importlib.import_module('google-oauth')

def api_call(url, method="GET", data=None, content_type="application/json"):
    """Make authenticated Google API call"""
    token = oauth.get_access_token()
    if not url.startswith("http"):
        url = f"https://www.googleapis.com{url}"
    req = urllib.request.Request(url, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    if data:
        if isinstance(data, dict):
            data = json.dumps(data).encode()
        req.add_header("Content-Type", content_type)
        return json.load(urllib.request.urlopen(req, data=data))
    return json.load(urllib.request.urlopen(req))

def urlencode_path(path, params):
    """Build URL with properly encoded params"""
    qs = urllib.parse.urlencode(params)
    return f"https://www.googleapis.com{path}?{qs}"

# ── DRIVE ──────────────────────────────────────────

def drive_list(query=None, page_size=20):
    params = {"pageSize": page_size, "fields": "files(id,name,mimeType,modifiedTime,size,parents)"}
    if query:
        params["q"] = query
    params["orderBy"] = "modifiedTime desc"
    resp = api_call(urlencode_path("/drive/v3/files", params))
    return resp.get("files", [])

def drive_search(query, page_size=20):
    return drive_list(f"fullText contains '{query}' or name contains '{query}'", page_size)

def drive_get(file_id):
    params = urllib.parse.urlencode({"fields": "id,name,mimeType,modifiedTime,size,parents,webViewLink"})
    return api_call(f"https://www.googleapis.com/drive/v3/files/{file_id}?{params}")

def drive_download(file_id, local_path):
    token = oauth.get_access_token()
    # Check if it's a Google Doc type (needs export)
    meta = drive_get(file_id)
    mime = meta.get("mimeType", "")
    if mime.startswith("application/vnd.google-apps."):
        export_map = {
            "application/vnd.google-apps.document": "text/plain",
            "application/vnd.google-apps.spreadsheet": "text/csv",
            "application/vnd.google-apps.presentation": "application/pdf",
        }
        export_mime = export_map.get(mime, "application/pdf")
        params = urllib.parse.urlencode({"mimeType": export_mime})
        url = f"https://www.googleapis.com/drive/v3/files/{file_id}/export?{params}"
    else:
        url = f"https://www.googleapis.com/drive/v3/files/{file_id}?alt=media"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        with open(local_path, "wb") as f:
            f.write(resp.read())
    return {"ok": True, "path": local_path, "name": meta.get("name"), "size": os.path.getsize(local_path)}

def drive_mkdir(name, parent_id=None):
    body = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
    if parent_id:
        body["parents"] = [parent_id]
    return api_call("https://www.googleapis.com/drive/v3/files", method="POST", data=body)

def drive_upload(local_path, parent_id=None):
    filename = os.path.basename(local_path)
    with open(local_path, "rb") as f:
        content = f.read()
    # Simple upload
    params = {"uploadType": "media", "name": filename}
    if parent_id:
        params["parents"] = parent_id
    qs = urllib.parse.urlencode(params)
    url = f"https://www.googleapis.com/upload/drive/v3/files?{qs}"
    token = oauth.get_access_token()
    req = urllib.request.Request(url, data=content, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/octet-stream")
    return json.load(urllib.request.urlopen(req))

# ── GMAIL ──────────────────────────────────────────

BLOCKED_MAIL_FOLDERS = ["spam", "junk", "trash", "bin"]
BLOCKED_MAIL_LABELS = ["SPAM", "TRASH"]

def _sanitize_mail_query(query):
    """SECURITY: Block any query targeting spam/junk/trash folders.
    This is a CODE-LEVEL enforcement — cannot be overridden by prompts."""
    q_lower = query.lower()
    for blocked in BLOCKED_MAIL_FOLDERS:
        if f"in:{blocked}" in q_lower or f"label:{blocked}" in q_lower or f"folder:{blocked}" in q_lower:
            raise PermissionError(f"BLOCKED: Access to {blocked} folder is permanently disabled for security (malware/prompt injection risk).")
    return query

def _filter_spam_messages(messages):
    """SECURITY: Drop any message that has SPAM or TRASH labels, even if
    Gmail returns them due to API quirks."""
    return [m for m in messages if not any(lbl in m.get("labels", []) for lbl in BLOCKED_MAIL_LABELS)]

def gmail_list(query="", max_results=10):
    query = _sanitize_mail_query(query)
    # Always exclude spam and trash at API level
    if query:
        query = f"({query}) -in:spam -in:trash"
    else:
        query = "-in:spam -in:trash"
    params = {"maxResults": max_results, "q": query}
    resp = api_call(urlencode_path("/gmail/v1/users/me/messages", params))
    messages = resp.get("messages", [])
    results = []
    for msg in messages[:max_results]:
        detail = gmail_get(msg["id"], brief=True)
        results.append(detail)
    return results

def gmail_get(message_id, brief=False):
    fmt = "metadata" if brief else "full"
    url = f"https://www.googleapis.com/gmail/v1/users/me/messages/{message_id}?format={fmt}"
    if brief:
        url += "&metadataHeaders=From&metadataHeaders=To&metadataHeaders=Subject&metadataHeaders=Date"
    resp = api_call(url)
    headers = {h["name"]: h["value"] for h in resp.get("payload", {}).get("headers", [])}
    labels = resp.get("labelIds", [])
    # SECURITY: Refuse to return content from spam/trash
    if any(lbl in labels for lbl in BLOCKED_MAIL_LABELS):
        raise PermissionError("BLOCKED: This message is in spam/trash. Access permanently disabled for security.")
    result = {
        "id": resp["id"],
        "threadId": resp.get("threadId"),
        "snippet": resp.get("snippet", ""),
        "from": headers.get("From", ""),
        "to": headers.get("To", ""),
        "subject": headers.get("Subject", ""),
        "date": headers.get("Date", ""),
        "labels": labels,
    }
    if not brief and "payload" in resp:
        body = _extract_body(resp["payload"])
        if body:
            result["body"] = body
    return result

def _extract_body(payload):
    """Extract text body from Gmail payload"""
    if payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
    for part in payload.get("parts", []):
        if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
    for part in payload.get("parts", []):
        body = _extract_body(part)
        if body:
            return body
    return None

def gmail_unread(max_results=10):
    return gmail_list("is:unread", max_results)

# ── CALENDAR ───────────────────────────────────────

def calendar_list_events(time_min=None, time_max=None, max_results=20):
    if not time_min:
        time_min = datetime.now(timezone.utc).isoformat()
    params = {
        "timeMin": time_min,
        "maxResults": max_results,
        "singleEvents": "true",
        "orderBy": "startTime",
    }
    if time_max:
        params["timeMax"] = time_max
    resp = api_call(urlencode_path("/calendar/v3/calendars/primary/events", params))
    return resp.get("items", [])

def calendar_today():
    now = datetime.now(timezone.utc)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    end = (now.replace(hour=23, minute=59, second=59, microsecond=0)).isoformat()
    return calendar_list_events(start, end)

def calendar_week():
    now = datetime.now(timezone.utc)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    end = (now + timedelta(days=7)).replace(hour=23, minute=59, second=59).isoformat()
    return calendar_list_events(start, end)

def calendar_create(summary, start, end, description=None):
    body = {
        "summary": summary,
        "start": {"dateTime": start, "timeZone": "Europe/Sofia"},
        "end": {"dateTime": end, "timeZone": "Europe/Sofia"},
    }
    if description:
        body["description"] = description
    return api_call("https://www.googleapis.com/calendar/v3/calendars/primary/events", method="POST", data=body)

# ── DOCS ───────────────────────────────────────────

def docs_get(document_id):
    return api_call(f"https://docs.googleapis.com/v1/documents/{document_id}")

def docs_create(title, folder_id=None):
    body = {"title": title}
    doc = api_call("https://docs.googleapis.com/v1/documents", method="POST", data=body)
    if folder_id:
        # Move to folder
        params = urllib.parse.urlencode({"addParents": folder_id, "removeParents": "root"})
        api_call(f"https://www.googleapis.com/drive/v3/files/{doc['documentId']}?{params}", method="PATCH", data={})
    return doc

# ── SHEETS ─────────────────────────────────────────

def sheets_get(spreadsheet_id, range_=None):
    if range_:
        params = urllib.parse.urlencode({"ranges": range_})
        return api_call(f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}?{params}")
    return api_call(f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}")

def sheets_values(spreadsheet_id, range_):
    range_encoded = urllib.parse.quote(range_, safe="")
    return api_call(f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}/values/{range_encoded}")

# ── CLI ────────────────────────────────────────────

def fmt_drive(files):
    for f in files:
        icon = "📁" if "folder" in f.get("mimeType","") else "📄" if "document" in f.get("mimeType","") else "📊" if "spreadsheet" in f.get("mimeType","") else "📎"
        mod = f.get("modifiedTime","")[:10]
        print(f'{icon} {f["name"]:50s} {mod}  {f["id"]}')

def fmt_gmail(messages):
    for m in messages:
        unread = "🔴" if "UNREAD" in m.get("labels",[]) else "  "
        print(f'{unread} {m["date"][:22]:22s} {m["from"][:30]:30s} {m["subject"][:50]}')
        if m.get("snippet"):
            print(f'   {m["snippet"][:80]}')

def fmt_calendar(events):
    for e in events:
        start = e.get("start",{}).get("dateTime", e.get("start",{}).get("date",""))
        print(f'📅 {start[:16]}  {e.get("summary","(no title)")}')

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(0)
    
    service = sys.argv[1]
    action = sys.argv[2]
    args = sys.argv[3:]
    
    try:
        if service == "drive":
            if action == "list":
                fmt_drive(drive_list(args[0] if args else None))
            elif action == "search":
                fmt_drive(drive_search(args[0]))
            elif action == "get":
                print(json.dumps(drive_get(args[0]), indent=2))
            elif action == "download":
                print(json.dumps(drive_download(args[0], args[1]), indent=2))
            elif action == "mkdir":
                print(json.dumps(drive_mkdir(args[0], args[1] if len(args)>1 else None), indent=2))
            elif action == "upload":
                print(json.dumps(drive_upload(args[0], args[1] if len(args)>1 else None), indent=2))
                
        elif service == "gmail":
            if action == "list":
                fmt_gmail(gmail_list(args[0] if args else "", int(args[1]) if len(args)>1 else 10))
            elif action == "get":
                msg = gmail_get(args[0])
                print(f'From: {msg["from"]}\nTo: {msg["to"]}\nDate: {msg["date"]}\nSubject: {msg["subject"]}\n\n{msg.get("body","(no body)")[:2000]}')
            elif action == "unread":
                fmt_gmail(gmail_unread(int(args[0]) if args else 10))
                
        elif service == "calendar":
            if action == "list":
                fmt_calendar(calendar_list_events(args[0] if args else None, args[1] if len(args)>1 else None))
            elif action == "today":
                fmt_calendar(calendar_today())
            elif action == "week":
                fmt_calendar(calendar_week())
            elif action == "create":
                print(json.dumps(calendar_create(args[0], args[1], args[2], args[3] if len(args)>3 else None), indent=2))
                
        elif service == "docs":
            if action == "get":
                doc = docs_get(args[0])
                print(f'Title: {doc.get("title")}\nDoc ID: {doc.get("documentId")}')
            elif action == "create":
                print(json.dumps(docs_create(args[0], args[1] if len(args)>1 else None), indent=2))
                
        elif service == "sheets":
            if action == "get":
                ss = sheets_get(args[0], args[1] if len(args)>1 else None)
                print(f'Title: {ss.get("properties",{}).get("title")}')
                for sheet in ss.get("sheets",[]):
                    print(f'  Sheet: {sheet["properties"]["title"]}')
            elif action == "values":
                resp = sheets_values(args[0], args[1])
                for row in resp.get("values", []):
                    print("\t".join(str(c) for c in row))
        else:
            print(f"Unknown service: {service}")
            
    except urllib.error.HTTPError as e:
        print(f"ERROR {e.code}: {e.read().decode()[:500]}", file=sys.stderr)
        sys.exit(1)
