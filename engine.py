from features import parse_email, analyze_rules, url_details
import ml

ADVICE = {
 "PHISHING": "Do NOT click any link, open attachments, reply, or enter credentials. Report it as phishing in Gmail and delete it. If you already clicked or typed a password: change that password immediately and enable 2-step verification.",
 "SPAM": "Unsolicited bulk/promotional mail. Mark it as spam and delete it. Do not click links or use unknown 'unsubscribe' links.",
 "LEGITIMATE": "No strong warning signs found. Still verify any unexpected request for money or credentials through the company's official app or website.",
}

def analyze(raw):
    p = parse_email(raw)
    sig = analyze_rules(p)
    rule = max(0, min(100, sum(s["points"] for s in sig)))
    probs = ml.predict(p["subject"] + " " + p["body"])
    ml_bad = (1 - probs.get("legitimate", 1)) if probs else 0
    risk = min(100, round(0.7 * rule + 0.3 * ml_bad * 100)) if probs else rule
    keys = {s["key"] for s in sig if s["points"] > 0}
    strong = keys & {"lookalike", "auth_fail"}
    floor = bool(strong) and risk < 60
    if floor: risk = 60                                   # impersonation / spoofing always means high risk
    if strong or (len(keys & {"credential", "urgent", "url"}) >= 2 and risk >= 50):
        label = "PHISHING"
    elif "spam" in keys and risk >= 40:
        label = "SPAM"
    else:
        label = "LEGITIMATE"
    top = [s["title"].lower() for s in sorted(sig, key=lambda s: -s["points"]) if s["points"] > 0][:3]
    if label == "LEGITIMATE":
        why = "No strong evidence of phishing or spam was found, so the risk stays low."
        if any(s["key"] == "auth_ok" for s in sig): why += " The sender also passed Gmail's SPF/DKIM/DMARC authentication."
    else:
        kind = "tries to steal credentials or impersonate a trusted sender" if label == "PHISHING" else "looks like bulk promotional mail"
        why = f"Classified as {label} because it {kind}. Strongest evidence: " + ", ".join(top) + "."
        if strong: why += " A look-alike domain or failed sender authentication always means high risk."
    ml_pct = round(ml_bad * 100)
    formula = (f"Risk = 0.7 x rule score ({rule}) + 0.3 x ML maliciousness ({ml_pct}) = {risk}" if probs else f"Risk = rule score = {rule}")
    if floor: formula += "  (raised to the minimum of 60 for impersonation)"
    return {"label": label, "risk": risk, "rule_score": rule, "ml_risk": ml_pct,
            "ml_probs": {k: round(float(v), 3) for k, v in probs.items()}, "signals": sig,
            "reasons": [s["reason"] for s in sig] or ["No suspicious signals found"],
            "url_details": url_details(p), "why_label": why, "formula": formula, "advice": ADVICE[label],
            "sender": p["sender"], "sender_domain": p["sender_domain"], "reply_to": p["reply_to"],
            "authentication": p["auth"], "subject": p["subject"], "urls": p["urls"]}
