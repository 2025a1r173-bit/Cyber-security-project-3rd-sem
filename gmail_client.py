"""Gmail OAuth 2.0 (read-only) + message fetching. Google libs are imported lazily so the
rest of the app still runs if they are not installed."""
import os, base64, imaplib
os.environ.setdefault("OAUTHLIB_INSECURE_TRANSPORT", "1")   # allow http://127.0.0.1 for local demo
os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
SECRETS, TOKEN = "client_secret.json", "token.json"
REDIRECT = "http://127.0.0.1:5000/gmail/callback"

def configured():
    return os.path.exists(SECRETS)

def make_flow():
    from google_auth_oauthlib.flow import Flow
    return Flow.from_client_secrets_file(SECRETS, scopes=SCOPES, redirect_uri=REDIRECT)

def creds():
    """Saved credentials (auto-refreshed) or None."""
    if not os.path.exists(TOKEN):
        return None
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    c = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if not c.valid:
        if c.refresh_token:
            c.refresh(Request()); open(TOKEN, "w").write(c.to_json())
        else:
            return None
    return c

def service():
    from googleapiclient.discovery import build
    return build("gmail", "v1", credentials=creds(), cache_discovery=False)

def profile():
    return service().users().getProfile(userId="me").execute().get("emailAddress")

def list_messages(box="INBOX", n=15):
    """Latest n messages with their raw RFC-822 text (so each can be scored straight away)."""
    svc = service()
    ids = svc.users().messages().list(userId="me", labelIds=[box], maxResults=n).execute().get("messages", [])
    out = []
    for m in ids:
        d = svc.users().messages().get(userId="me", id=m["id"], format="raw").execute()
        out.append({"id": m["id"], "snippet": d.get("snippet", ""), "gmail_spam": "SPAM" in d.get("labelIds", []),
                    "raw": base64.urlsafe_b64decode(d["raw"]).decode("utf-8", errors="replace")})
    return out

def raw_message(msg_id):
    d = service().users().messages().get(userId="me", id=msg_id, format="raw").execute()
    return base64.urlsafe_b64decode(d["raw"]).decode("utf-8", errors="replace")

IMAP = {"user": None, "pw": None}   # kept in memory only, never written to disk

def imap_connect(user, pw):
    m = imaplib.IMAP4_SSL("imap.gmail.com")
    try:
        m.login(user, pw)
    finally:
        try: m.logout()
        except Exception: pass
    IMAP.update(user=user, pw=pw)

def imap_list(box="INBOX", n=15):
    folder = '"[Gmail]/Spam"' if box == "SPAM" else "INBOX"
    m = imaplib.IMAP4_SSL("imap.gmail.com"); m.login(IMAP["user"], IMAP["pw"]); m.select(folder, readonly=True)
    ids = m.search(None, "ALL")[1][0].split()[-n:][::-1]
    out = []
    for i in ids:
        d = m.fetch(i, "(BODY.PEEK[]<0.200000>)")[1]          # first 200 KB is plenty for analysis
        out.append({"id": i.decode(), "snippet": "", "gmail_spam": box == "SPAM",
                    "raw": d[0][1].decode("utf-8", errors="replace")})
    m.logout()
    return out

def logout():
    IMAP.update(user=None, pw=None)
    if os.path.exists(TOKEN):
        os.remove(TOKEN)
