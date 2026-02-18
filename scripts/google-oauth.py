#!/usr/bin/env python3
"""Google OAuth2 flow for OpenClaw - headless/CLI version"""
import os
import sys
import json
import urllib.request
import urllib.parse

CLIENT_ID = os.environ["GOOGLE_CLIENT_ID"]
CLIENT_SECRET = os.environ["GOOGLE_CLIENT_SECRET"]
REDIRECT_URI = "http://localhost:3000/oauth/callback"
TOKEN_FILE = "/home/node/.openclaw/workspace/.google-tokens.json"

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/spreadsheets",
]

def get_auth_url():
    """Generate the OAuth authorization URL"""
    params = urllib.parse.urlencode({
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
    })
    return f"https://accounts.google.com/o/oauth2/v2/auth?{params}"

def exchange_code(code):
    """Exchange authorization code for tokens"""
    data = urllib.parse.urlencode({
        "code": code,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    resp = json.load(urllib.request.urlopen(req))
    with open(TOKEN_FILE, "w") as f:
        json.dump(resp, f, indent=2)
    os.chmod(TOKEN_FILE, 0o600)
    return resp

def refresh_token():
    """Refresh the access token using stored refresh token"""
    with open(TOKEN_FILE) as f:
        tokens = json.load(f)
    data = urllib.parse.urlencode({
        "refresh_token": tokens["refresh_token"],
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    resp = json.load(urllib.request.urlopen(req))
    tokens["access_token"] = resp["access_token"]
    if "refresh_token" in resp:
        tokens["refresh_token"] = resp["refresh_token"]
    with open(TOKEN_FILE, "w") as f:
        json.dump(tokens, f, indent=2)
    os.chmod(TOKEN_FILE, 0o600)
    return tokens["access_token"]

def get_access_token():
    """Get a valid access token (refresh if needed)"""
    if not os.path.exists(TOKEN_FILE):
        print("ERROR: No tokens found. Run: python3 google-oauth.py auth", file=sys.stderr)
        sys.exit(1)
    return refresh_token()

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    
    if cmd == "auth":
        print(get_auth_url())
    elif cmd == "exchange":
        code = sys.argv[2] if len(sys.argv) > 2 else input("Paste auth code: ")
        resp = exchange_code(code)
        print("OK: Tokens saved. Access token expires in", resp.get("expires_in", "?"), "seconds")
    elif cmd == "token":
        print(get_access_token())
    elif cmd == "test":
        token = get_access_token()
        req = urllib.request.Request("https://www.googleapis.com/drive/v3/about?fields=user")
        req.add_header("Authorization", f"Bearer {token}")
        resp = json.load(urllib.request.urlopen(req))
        print(json.dumps(resp, indent=2))
    else:
        print("Usage: google-oauth.py [auth|exchange CODE|token|test]")
