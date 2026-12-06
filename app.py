import os, sqlite3
from flask import Flask, request, jsonify, render_template, redirect, session
import imaplib
import gmail_client as gm
from features import parse_email
from engine import analyze

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "phishlens-dev-key")
DB = "history.db"

def db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, ts TEXT DEFAULT CURRENT_TIMESTAMP,"
              "subject TEXT, label TEXT, risk INTEGER)")
    return c

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/analyze")
def run():
    raw = (request.get_json(silent=True) or {}).get("email", "").strip()
    if not raw:
        return jsonify(error="Paste an email first"), 400
    res = analyze(raw)
    with db() as c:
        c.execute("INSERT INTO history(subject,label,risk) VALUES(?,?,?)",
                  (res["subject"] or raw[:40], res["label"], res["risk"]))
    return jsonify(res)

@app.get("/history")
def history():
    with db() as c:
        rows = c.execute("SELECT ts,subject,label,risk FROM history ORDER BY id DESC LIMIT 10").fetchall()
    return jsonify([dict(zip(("ts", "subject", "label", "risk"), r)) for r in rows])

# ---------- Gmail OAuth integration ----------
@app.get("/gmail/status")
def gmail_status():
    if gm.IMAP["user"]:
        return jsonify(connected=True, configured=gm.configured(), email=gm.IMAP["user"], mode="app-password")
    if not gm.configured():
        return jsonify(connected=False, configured=False)
    try:
        if gm.creds():
            return jsonify(connected=True, configured=True, email=gm.profile(), mode="oauth")
    except Exception as e:
        return jsonify(connected=False, configured=True, error=str(e))
    return jsonify(connected=False, configured=True)

@app.post("/gmail/imap")
def gmail_imap():
    """Quick connect with a Gmail App Password (local machine only)."""
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return jsonify(error="Only allowed from this machine"), 403
    d = request.get_json(silent=True) or {}
    user, pw = str(d.get("email", "")).strip(), str(d.get("password", "")).replace(" ", "")
    if "@" not in user or len(pw) < 12:
        return jsonify(error="Enter your Gmail address and the 16-letter app password"), 400
    try:
        gm.imap_connect(user, pw)
    except imaplib.IMAP4.error:
        return jsonify(error="Gmail rejected the login. Use the 16-letter App Password (not your normal password) and make sure IMAP is enabled in Gmail settings."), 401
    except Exception as e:
        return jsonify(error=f"Could not reach Gmail: {e}"), 502
    return jsonify(ok=True)

@app.post("/gmail/setup")
def gmail_setup():
    """Save an uploaded client_secret.json (local machine only)."""
    import json
    if request.remote_addr not in ("127.0.0.1", "::1"):
        return jsonify(error="Setup is only allowed from this machine"), 403
    try:
        data = json.loads((request.get_json(silent=True) or {}).get("content", ""))
        cfg = data.get("web") or data.get("installed")
        assert cfg and cfg.get("client_id") and cfg.get("client_secret")
    except Exception:
        return jsonify(error="That is not a valid Google OAuth client JSON (needs client_id and client_secret)"), 400
    open(gm.SECRETS, "w").write(json.dumps(data))
    return jsonify(ok=True)

@app.get("/gmail/login")
def gmail_login():
    if not gm.configured():
        return "client_secret.json not found - see GMAIL_SETUP.md", 400
    flow = gm.make_flow()
    url, state = flow.authorization_url(access_type="offline", prompt="consent", include_granted_scopes="true")
    session["state"], session["verifier"] = state, getattr(flow, "code_verifier", None)
    return redirect(url)

@app.get("/gmail/callback")
def gmail_callback():
    if request.args.get("state") != session.get("state"):
        return "State mismatch - open the app via http://127.0.0.1:5000 (not localhost) and retry", 400
    flow = gm.make_flow()
    if session.get("verifier"):
        flow.code_verifier = session["verifier"]
    flow.fetch_token(authorization_response=request.url)
    open(gm.TOKEN, "w").write(flow.credentials.to_json())
    return redirect("/")

@app.get("/gmail/messages")
def gmail_messages():
    box = request.args.get("box", "INBOX")
    try:
        if box == "DEMO":
            from samples import DEMO
            msgs = DEMO
        else:
            msgs = (gm.imap_list if gm.IMAP["user"] else gm.list_messages)("SPAM" if box == "SPAM" else "INBOX")
    except Exception as e:
        return jsonify(error=f"Gmail error: {e}"), 500
    out = []
    for m in msgs:
        r = analyze(m["raw"])
        out.append({"id": m["id"], "snippet": m["snippet"] or parse_email(m["raw"])["body"][:90], "gmail_spam": m["gmail_spam"],
                    "from": r["sender"], "subject": r["subject"] or "(no subject)", "result": r})
    return jsonify(out)

@app.post("/log")
def log():
    d = request.get_json(silent=True) or {}
    with db() as c:
        c.execute("INSERT INTO history(subject,label,risk) VALUES(?,?,?)",
                  (str(d.get("subject", ""))[:80], str(d.get("label", "")), int(d.get("risk", 0))))
    return jsonify(ok=True)

@app.post("/gmail/logout")
def gmail_logout():
    gm.logout()
    return jsonify(ok=True)

if __name__ == "__main__":
    app.run(debug=True)
