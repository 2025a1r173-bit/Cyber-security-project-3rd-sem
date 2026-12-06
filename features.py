import re, html, email
"""Email parser + rule-based signal detection (the baseline engine)."""
from email import policy
from email.utils import parseaddr
from urllib.parse import urlparse

BRANDS = {
 "paypal": ["paypal.com", "paypalobjects.com"],
 "google": ["google.com", "gmail.com", "googleapis.com", "gstatic.com", "googleusercontent.com", "youtube.com", "google.co.in"],
 "amazon": ["amazon.com", "amazon.in", "amazonaws.com", "amazonses.com", "amazon.co.uk"],
 "microsoft": ["microsoft.com", "outlook.com", "live.com", "office.com", "microsoftonline.com", "office365.com"],
 "apple": ["apple.com", "icloud.com"], "netflix": ["netflix.com"], "instagram": ["instagram.com"],
 "facebook": ["facebook.com", "fb.com", "facebookmail.com", "fbcdn.net"], "linkedin": ["linkedin.com", "licdn.com"],
 "sbi": ["sbi.co.in", "onlinesbi.sbi", "onlinesbi.com", "sbicard.com"], "hdfc": ["hdfcbank.com", "hdfcbank.net"],
 "icici": ["icicibank.com"], "axis": ["axisbank.com"], "flipkart": ["flipkart.com"], "naukri": ["naukri.com"],
 "groww": ["groww.in"], "paytm": ["paytm.com", "paytm.in"], "zerodha": ["zerodha.com"]}
SUSP = ["secure", "login", "verify", "verification", "support", "account", "update", "alert", "kyc", "help",
        "service", "billing", "confirm", "wallet"]
URGENT = ["urgent", "immediately", "within 24 hours", "suspended", "final notice", "verify now", "last warning",
          "locked", "deactivated", "account will be", "expire"]
CRED_STRONG = ["verify your", "confirm your", "update your account", "account needs", "card number", "cvv", "otp",
               "ssn", "enter your password", "share your"]
CRED_WEAK = ["password", "login", "log in", "sign in", "pin", "bank account", "credit card"]
SPAM = ["lottery", "winner", "free gift", "prize", "congratulations", "100% free", "cheap", "viagra",
        "earn money", "work from home", "click here to claim"]
SHORT = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy"}
URL_RE = re.compile(r'https?://[^\s<>"\')]+', re.I)
HREF_RE = re.compile(r'<a\s[^>]*?href\s*=\s*["\']\s*(https?://[^"\'\s>]+)', re.I)
LEET = str.maketrans("0135@", "olesa")
HARD = {"IP address used as link", "shortened link hides destination", "'@' trick in URL", "punycode domain"}

def base(host):
    p = host.lower().strip(".").split(".")
    if len(p) >= 3 and p[-2] in ("co", "com", "org", "gov", "ac") and len(p[-1]) == 2:
        return ".".join(p[-3:])
    return ".".join(p[-2:])

def html_to_text(s):
    s = re.sub(r"(?is)<(head|style|script)[^>]*>.*?</\1>", " ", s)      # drop CSS / JS / head
    s = re.sub(r"(?s)<!--.*?-->", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|li|h\d)>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

def parse_email(raw):
    raw = raw.strip()
    sender = subject = reply = ""
    auth = {}
    if re.search(r"^(From|Subject):", raw, re.I | re.M):
        msg = email.message_from_string(raw, policy=policy.default)
        sender, subject = msg.get("From", ""), msg.get("Subject", "")
        reply = parseaddr(msg.get("Reply-To", ""))[1]
        ar = str(msg.get("Authentication-Results", "")).lower()       # added by Gmail: SPF / DKIM / DMARC verdicts
        auth = {k: m.group(1) for k in ("spf", "dkim", "dmarc") if (m := re.search(k + r"=(\w+)", ar))}
        parts = []
        for part in msg.walk():
            if part.get_content_type() in ("text/plain", "text/html"):
                try: parts.append((part.get_content_type(), part.get_content()))
                except Exception: pass
        urls = []
        for ctype, content in parts:                                  # clickable links only, not images / CSS / fonts
            urls += HREF_RE.findall(content) if ctype == "text/html" else URL_RE.findall(content)
        plain = [t for c, t in parts if c == "text/plain" and t.strip()]
        body = html_to_text(plain[0] if plain else (parts[0][1] if parts else ""))
        has_form = any("<form" in t.lower() for _, t in parts)
    else:
        urls = HREF_RE.findall(raw) + URL_RE.findall(html_to_text(raw))
        body, has_form = html_to_text(raw), "<form" in raw.lower()
    addr = parseaddr(sender)[1]
    domain = addr.split("@")[-1].lower() if "@" in addr else ""
    urls = [u for u in dict.fromkeys(html.unescape(u).rstrip(".,;)") for u in urls)]
    return {"sender": sender, "sender_domain": domain, "reply_to": reply, "subject": subject, "body": body,
            "urls": urls, "has_form": has_form, "auth": auth}

EXPLAIN = {
 "lookalike": ("Look-alike domain", "Attackers register domains that differ from a real brand by one character (paypa1 vs paypal) or add words like 'secure' or 'login'. Real brands only email from their official domains."),
 "urgent": ("Urgent / threatening language", "Urgency pushes people to act before thinking. Genuine services rarely threaten to suspend or lock an account within hours."),
 "credential": ("Credential / sensitive data request", "Real companies never ask for passwords, OTPs, PINs or card numbers by email. Stealing exactly these is the goal of phishing."),
 "url": ("Suspicious links", "Links are where the attack happens. IP-address hosts, URL shorteners, '@' tricks or a link domain different from the sender can hide the real destination."),
 "spam": ("Spam / promotional wording", "Lottery, prize and 'free gift' wording is typical of bulk unsolicited mail that lures you into scams."),
 "structure": ("Mass-mail email structure", "ALL CAPS, many '!', generic greetings ('Dear customer'), embedded forms or a Reply-To that differs from the sender are common in mass-produced attack emails."),
 "auth_fail": ("Failed sender authentication", "Gmail checks SPF, DKIM and DMARC to confirm an email really comes from the domain it claims. A failure means the sender may be spoofed."),
 "auth_ok": ("Sender authenticated", "SPF/DKIM/DMARC passed, so the email genuinely comes from the sender's domain. This lowers the risk (it does not prove the domain is trustworthy, so look-alike domains are still checked)."),
}

def lookalike(host):
    lab = base(host).split(".")[0]
    norm = lab.translate(LEET)
    toks = re.split(r"[-_.]", norm)
    for brand, official in BRANDS.items():
        if base(host) in official: continue
        if brand in toks or norm.startswith(brand) or norm.endswith(brand):
            if lab != norm or brand in toks or any(w in norm for w in SUSP):
                return brand

def url_flags(u, sender_domain):
    h = urlparse(u).hostname or ""
    f = []
    if re.fullmatch(r"[\d.]+", h): f.append("IP address used as link")
    if h in SHORT: f.append("shortened link hides destination")
    if "@" in u.split("//", 1)[-1].split("/")[0]: f.append("'@' trick in URL")
    if "xn--" in h: f.append("punycode domain")
    if h.count(".") >= 5: f.append("too many subdomains")
    if u.lower().startswith("http://"): f.append("insecure http link")
    if sender_domain and h and base(h) != base(sender_domain) and h not in SHORT:
        f.append("link domain differs from sender domain")
    return h, f

def url_details(p):
    return [{"url": u, "host": h, "flags": f} for u in p["urls"][:15] for h, f in [url_flags(u, p["sender_domain"])]]

def analyze_rules(p):
    """Returns signals: {key, title, points, reason, explain}. Negative points = trust signals."""
    sig = []
    def add(key, points, reason):
        t, ex = EXPLAIN[key]; sig.append({"key": key, "title": t, "points": points, "reason": reason, "explain": ex})
    txt = (p["subject"] + " " + p["body"]).lower()
    hits = lambda words: [k for k in words if re.search(r"\b" + re.escape(k) + r"\b", txt)]
    hosts = list(dict.fromkeys(h for h in [p["sender_domain"]] + [urlparse(u).hostname or "" for u in p["urls"]] if h))

    for h in hosts:
        b = lookalike(h)
        if b:
            add("lookalike", 30, f"'{h}' imitates {b} but is not an official {b} domain"); break
    u = hits(URGENT)
    if u: add("urgent", 25 if len(u) >= 3 else 15, "Found urgency phrases: " + ", ".join(u[:4]))
    cs, cw = hits(CRED_STRONG), hits(CRED_WEAK)
    if cs: add("credential", 25 if len(cs) >= 2 else 15, "Asks for sensitive data: " + ", ".join(cs[:4]))
    elif cw and u: add("credential", 15, "Sensitive words together with urgency: " + ", ".join(cw[:3]))

    pts, bad = 0, []
    for d in url_details(p):
        for f in d["flags"]:
            if f not in bad: bad.append(f); pts += 15 if f in HARD else 5
    if bad: add("url", min(30, pts), "; ".join(bad[:4]))
    sp = hits(SPAM)
    if sp: add("spam", 25 if len(sp) >= 3 else 15, "Found promotional phrases: " + ", ".join(sp[:4]))

    st = []
    letters = [ch for ch in p["subject"] + p["body"] if ch.isalpha()]
    if len(letters) > 20 and sum(ch.isupper() for ch in letters) / len(letters) > 0.3: st.append("excessive CAPS")
    if txt.count("!") >= 3: st.append("many exclamation marks")
    if re.search(r"dear (customer|user|member|client)", txt): st.append("generic greeting")
    if p["reply_to"] and p["sender_domain"] and base(p["reply_to"].split("@")[-1]) != base(p["sender_domain"]):
        st.append("Reply-To differs from sender")
    if p["has_form"]: st.append("embedded form")
    if st: add("structure", min(15, 5 * len(st)), ", ".join(st))

    a = p["auth"]
    if a.get("dmarc") == "fail" or a.get("spf") in ("fail", "softfail") or a.get("dkim") == "fail":
        add("auth_fail", 25, "Gmail reports: " + ", ".join(f"{k.upper()} {v}" for k, v in a.items()))
    elif not any(s["key"] == "lookalike" for s in sig) and (a.get("dmarc") == "pass" or (a.get("spf") == "pass" and a.get("dkim") == "pass")):
        add("auth_ok", -15, "Gmail reports: " + ", ".join(f"{k.upper()} {v}" for k, v in a.items()))
    return sig
