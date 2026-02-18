#!/usr/bin/env python3
"""
Yahoo Mail IMAP reader for OpenClaw.
READ-ONLY access via IMAP with app password.
DEFAULT: Only searches last 3 months. Use --months N to override.

Usage:
    python3 yahoo-mail.py unread [maxResults]
    python3 yahoo-mail.py list [query] [maxResults] [--months N]
    python3 yahoo-mail.py search <query> [maxResults] [--months N]
    python3 yahoo-mail.py get <messageNum>
    python3 yahoo-mail.py download <messageNum> <filename> <savePath>
    python3 yahoo-mail.py folders
"""
import os
import sys
import imaplib
import email
from email.header import decode_header
from datetime import datetime, timedelta
import re

# ── DEFAULT: Only search last 3 months unless told otherwise ──
DEFAULT_MONTHS_BACK = 3

EMAIL = os.environ["YAHOO_EMAIL"]
PASSWORD = os.environ["YAHOO_APP_PASSWORD"]
IMAP_SERVER = "imap.mail.yahoo.com"
IMAP_PORT = 993

# ── SECURITY: Blocked folders (same policy as Gmail) ──
BLOCKED_FOLDERS = {"spam", "junk", "trash", "bin", "bulk", "bulk mail", "[yahoo]/spam", "[yahoo]/trash", "[yahoo]/bulk mail"}

def _check_folder(folder):
    """SECURITY: Block access to spam/junk/trash folders.
    Code-level enforcement — cannot be overridden by prompts."""
    if folder.lower().strip('"') in BLOCKED_FOLDERS:
        raise PermissionError(f"BLOCKED: Access to '{folder}' folder is permanently disabled for security (malware/prompt injection risk).")

def connect():
    """Connect to Yahoo IMAP"""
    imap = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
    imap.login(EMAIL, PASSWORD)
    return imap

def decode_mime_header(header):
    """Decode MIME encoded header"""
    if not header:
        return ""
    parts = decode_header(header)
    result = []
    for part, charset in parts:
        if isinstance(part, bytes):
            result.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            result.append(part)
    return " ".join(result)

def extract_body(msg):
    """Extract text body from email message"""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or "utf-8"
                    return payload.decode(charset, errors="replace")
        # Fallback to HTML
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or "utf-8"
                    text = payload.decode(charset, errors="replace")
                    # Strip HTML tags (basic)
                    text = re.sub(r'<[^>]+>', '', text)
                    return text.strip()
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            return payload.decode(charset, errors="replace")
    return "(no body)"

def get_attachments(msg):
    """List attachments in message"""
    attachments = []
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_disposition() == "attachment":
                filename = decode_mime_header(part.get_filename() or "unnamed")
                size = len(part.get_payload(decode=True) or b"")
                attachments.append({"filename": filename, "size": size, "content_type": part.get_content_type()})
    return attachments

def save_attachment(msg, filename, save_path):
    """Save a specific attachment to disk"""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_disposition() == "attachment":
                att_name = decode_mime_header(part.get_filename() or "unnamed")
                if att_name == filename or filename in att_name:
                    data = part.get_payload(decode=True)
                    with open(save_path, "wb") as f:
                        f.write(data)
                    return {"ok": True, "path": save_path, "size": len(data)}
    return {"ok": False, "error": "Attachment not found"}

def list_folders():
    """List available IMAP folders"""
    imap = connect()
    status, folders = imap.list()
    result = []
    for f in folders:
        name = f.decode().split('"/"')[-1].strip().strip('"').strip()
        if name.lower() not in BLOCKED_FOLDERS:
            result.append(name)
    imap.logout()
    return result

def _since_date(months_back=None):
    """Return IMAP date string for N months ago. Default: DEFAULT_MONTHS_BACK."""
    months = months_back or DEFAULT_MONTHS_BACK
    d = datetime.now() - timedelta(days=months * 30)
    return d.strftime("%d-%b-%Y")

def list_messages(folder="INBOX", query=None, max_results=10, months_back=None):
    """List messages from a folder. Default: last 3 months only."""
    _check_folder(folder)
    imap = connect()
    imap.select(folder, readonly=True)
    
    since = _since_date(months_back)
    if query:
        # IMAP search — scoped to recent months
        search_criteria = f'(OR SUBJECT "{query}" FROM "{query}") SINCE {since}'
        status, msg_nums = imap.search(None, search_criteria)
    else:
        status, msg_nums = imap.search(None, f'SINCE {since}')
    
    nums = msg_nums[0].split()
    # Get most recent
    nums = nums[-max_results:] if len(nums) > max_results else nums
    nums.reverse()
    
    messages = []
    for num in nums:
        status, data = imap.fetch(num, "(RFC822.HEADER FLAGS)")
        if data[0] is None:
            continue
        msg = email.message_from_bytes(data[0][1])
        flags = data[0][0].decode() if data[0][0] else ""
        is_unread = "\\Seen" not in flags
        messages.append({
            "num": num.decode(),
            "from": decode_mime_header(msg.get("From", "")),
            "to": decode_mime_header(msg.get("To", "")),
            "subject": decode_mime_header(msg.get("Subject", "")),
            "date": msg.get("Date", ""),
            "unread": is_unread,
        })
    
    imap.logout()
    return messages

def get_message(msg_num, folder="INBOX"):
    """Get full message by number"""
    _check_folder(folder)
    imap = connect()
    imap.select(folder, readonly=True)
    
    status, data = imap.fetch(str(msg_num), "(RFC822)")
    if data[0] is None:
        imap.logout()
        return {"error": "Message not found"}
    
    msg = email.message_from_bytes(data[0][1])
    body = extract_body(msg)
    attachments = get_attachments(msg)
    
    result = {
        "num": msg_num,
        "from": decode_mime_header(msg.get("From", "")),
        "to": decode_mime_header(msg.get("To", "")),
        "subject": decode_mime_header(msg.get("Subject", "")),
        "date": msg.get("Date", ""),
        "body": body[:5000],
        "attachments": attachments,
    }
    
    imap.logout()
    return result

def download_attachment(msg_num, filename, save_path, folder="INBOX"):
    """Download attachment from a message"""
    _check_folder(folder)
    imap = connect()
    imap.select(folder, readonly=True)
    
    status, data = imap.fetch(str(msg_num), "(RFC822)")
    if data[0] is None:
        imap.logout()
        return {"error": "Message not found"}
    
    msg = email.message_from_bytes(data[0][1])
    result = save_attachment(msg, filename, save_path)
    imap.logout()
    return result

def unread_messages(max_results=10):
    """Get unread messages from INBOX"""
    imap = connect()
    imap.select("INBOX", readonly=True)
    status, msg_nums = imap.search(None, "UNSEEN")
    nums = msg_nums[0].split()
    nums = nums[-max_results:] if len(nums) > max_results else nums
    nums.reverse()
    
    messages = []
    for num in nums:
        status, data = imap.fetch(num, "(RFC822.HEADER)")
        if data[0] is None:
            continue
        msg = email.message_from_bytes(data[0][1])
        messages.append({
            "num": num.decode(),
            "from": decode_mime_header(msg.get("From", "")),
            "subject": decode_mime_header(msg.get("Subject", "")),
            "date": msg.get("Date", ""),
        })
    
    imap.logout()
    return messages

# ── CLI ────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    
    action = sys.argv[1]
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    # Parse --months N
    months_back = None
    if "--months" in sys.argv:
        idx = sys.argv.index("--months")
        if idx + 1 < len(sys.argv):
            months_back = int(sys.argv[idx + 1])
    
    try:
        if action == "unread":
            msgs = unread_messages(int(args[0]) if args else 10)
            for m in msgs:
                print(f'🔴 #{m["num"]:>5s}  {m["from"][:40]:40s}  {m["subject"][:50]}')
                print(f'         {m["date"]}')
            if not msgs:
                print("No unread messages.")
                
        elif action in ("list", "search"):
            query = args[0] if args else None
            max_r = int(args[1]) if len(args) > 1 else 10
            msgs = list_messages(query=query, max_results=max_r, months_back=months_back)
            for m in msgs:
                flag = "🔴" if m.get("unread") else "  "
                print(f'{flag} #{m["num"]:>5s}  {m["from"][:40]:40s}  {m["subject"][:50]}')
                print(f'         {m["date"]}')
                
        elif action == "get":
            msg = get_message(args[0])
            print(f'From: {msg["from"]}')
            print(f'To: {msg["to"]}')
            print(f'Date: {msg["date"]}')
            print(f'Subject: {msg["subject"]}')
            if msg.get("attachments"):
                print(f'\nAttachments:')
                for a in msg["attachments"]:
                    print(f'  📎 {a["filename"]} ({a["content_type"]}, {a["size"]} bytes)')
            print(f'\n{msg.get("body", "(no body)")[:3000]}')
            
        elif action == "download":
            result = download_attachment(args[0], args[1], args[2])
            print(f'{"OK" if result.get("ok") else "FAIL"}: {result}')
            
        elif action == "folders":
            for f in list_folders():
                print(f'📁 {f}')
                
        else:
            print(__doc__)
            
    except PermissionError as e:
        print(f"🔒 {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
