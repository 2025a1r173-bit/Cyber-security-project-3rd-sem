"""Demo inbox - works with no internet / no Google login (backup for the evaluation)."""
def _m(i, frm, subj, body, spam=False, html=None):
    raw = f"From: {frm}\nSubject: {subj}\n"
    if html:
        raw += 'MIME-Version: 1.0\nContent-Type: text/html; charset="utf-8"\n\n' + html
    else:
        raw += "\n" + body
    return {"id": f"demo{i}", "snippet": (body or "")[:90], "gmail_spam": spam, "raw": raw}

_HTML = """Authentication-Results: mx.google.com; dkim=pass header.i=@{d}; spf=pass smtp.mailfrom={d}; dmarc=pass header.from={d}
From: {n} <{u}@{d}>
Subject: {s}
MIME-Version: 1.0
Content-Type: text/html; charset="utf-8"

<html><head><link href="https://fonts.googleapis.com/css?family=Roboto" rel="stylesheet"><style>@media only screen and (max-width: 620px) {{ .c {{ width:100% }} }}</style></head>
<body><p>{b}</p><a href="https://click.{d}/track?id=1&amp;u=2">Open</a> <a href="https://www.{d}/unsubscribe">Unsubscribe</a></body></html>"""

DEMO = [
 _m(1, "PayPal Security <support@paypa1-secure.com>", "Your account needs verification",
    "Dear customer, your PayPal account will be suspended within 24 hours. Verify your password and OTP immediately: http://paypa1-secure.com/login"),
 _m(2, "SBI Alerts <alert@sbi-kyc-update.in>", "URGENT: KYC expired - account will be locked",
    "Dear user, your SBI account is locked. Confirm your card number and PIN now at http://203.0.113.9/sbi/kyc or the account will be deactivated!!!"),
 _m(3, "Lucky Draw <win@freeprizes.biz>", "YOU ARE A WINNER!!!",
    "Congratulations! Claim your free gift and lottery prize now!!! Buy now at a big discount.", spam=True),
 _m(4, "Prof Sharma <sharma@miet.ac.in>", "Assignment deadline extended",
    "Hi Sarthak, the assignment deadline is extended to next Wednesday. Regards, Prof. Sharma"),
 _m(5, "Amazon.in <shipment-tracking@amazon.in>", "Your order has shipped", "",
    html='<p>Your order #402-118 has shipped. Track it: <a href="https://www.amazon.in/gp/your-orders">https://www.amazon.in/gp/your-orders</a></p>'),
 _m(6, "GitHub <notifications@github.com>", "Pull request merged in phishlens",
    "Your pull request was merged. View it: https://github.com/team-n2/phishlens/pull/4"),
 {"id": "demo7", "snippet": "6 new jobs match your profile", "gmail_spam": False,
  "raw": _HTML.format(d="naukri.com", n="Naukri", u="info", s="6 new jobs match your profile", b="Sign in to your account to view jobs that match your profile.")},
 {"id": "demo8", "snippet": "A quick look at F&O trading", "gmail_spam": False,
  "raw": _HTML.format(d="groww.in", n="Groww", u="noreply", s="Market timings are changing", b="A quick look at the changes in F&amp;O trading this week.")},
]
