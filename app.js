const S = {
 phish: "From: PayPal Security <support@paypa1-secure.com>\nSubject: Your account needs verification\n\nDear customer, your PayPal account will be suspended within 24 hours. Verify your password and OTP immediately: http://paypa1-secure.com/login",
 spam: "From: Promo <deals@freeprizes.biz>\nSubject: YOU ARE A WINNER!!!\n\nCongratulations! Claim your free gift and lottery prize now!!! Buy now at a big discount.",
 legit: "From: Prof Sharma <sharma@miet.ac.in>\nSubject: Assignment deadline extended\n\nHi Sarthak, the assignment deadline is extended to next Wednesday. Regards, Prof. Sharma"};
const $ = id => document.getElementById(id);
const COL = l => l === "PHISHING" ? "#f85149" : l === "SPAM" ? "#d29922" : "#3fb950";
let configured = false;
/* ---------- animated network background ---------- */
(function(){
 const c = document.getElementById("bg"), x = c.getContext("2d"), reduce = matchMedia("(prefers-reduced-motion: reduce)").matches; let W, H, N = [];
 function size(){ W = c.width = innerWidth; H = c.height = innerHeight;
  N = Array.from({length: Math.min(80, Math.floor(W * H / 15000))}, () => ({x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .28, vy: (Math.random() - .5) * .28, r: 1.3 + Math.random() * 1.5, t: 0})); }
 function frame(){ x.clearRect(0, 0, W, H);
  for(const a of N){ a.x += a.vx; a.y += a.vy; if(a.x < 0 || a.x > W) a.vx *= -1; if(a.y < 0 || a.y > H) a.vy *= -1; if(a.t > 0) a.t -= .012; }
  for(let i = 0; i < N.length; i++) for(let k = i + 1; k < N.length; k++){ const a = N[i], b = N[k], d = Math.hypot(a.x - b.x, a.y - b.y);
   if(d < 150){ x.strokeStyle = "rgba(56,139,253," + (.18 * (1 - d / 150)) + ")"; x.beginPath(); x.moveTo(a.x, a.y); x.lineTo(b.x, b.y); x.stroke(); } }
  for(const a of N){ x.fillStyle = a.t > 0 ? "rgba(248,81,73," + (.4 + a.t * .6) + ")" : "rgba(120,170,255,.55)"; x.beginPath(); x.arc(a.x, a.y, a.r + (a.t > 0 ? a.t * 5 : 0), 0, 7); x.fill(); }
  if(Math.random() < .012) N[Math.floor(Math.random() * N.length)].t = 1;
  if(!reduce) requestAnimationFrame(frame); }
 addEventListener("resize", size); size(); frame();
})();
function showApp(on){ $("hero").hidden = on; $("app").hidden = !on; }

function el(tag, cls, txt){ const e = document.createElement(tag); if(cls) e.className = cls; if(txt !== undefined) e.textContent = txt; return e; }
function count(node, to, ms = 900, dec = 0){
  const t0 = performance.now();
  (function f(t){ const k = Math.min(1, (t - t0) / ms), v = to * (1 - Math.pow(1 - k, 3)); node.textContent = dec ? v.toFixed(dec) : Math.round(v); if(k < 1) requestAnimationFrame(f); })(t0);
}
const sec = (p, t) => p.appendChild(el("div", "sh", t));
function load(k){ $("email").value = S[k]; }
function openPanel(){ $("modal").hidden = false; $("panel").scrollTop = 0; }
function closeDetail(){ $("modal").hidden = true; }
document.addEventListener("keydown", e => { if(e.key === "Escape") closeDetail(); });

/* ---------- detailed explanation ---------- */
function openDetail(d, gmailSpam){
  const p = $("panel"); p.innerHTML = "";
  const x = el("button", "ghost close", "Close"); x.onclick = closeDetail; p.appendChild(x);
  p.appendChild(el("h2", "", d.subject || "(pasted email)")); p.appendChild(el("div", "meta", "From: " + (d.sender || "unknown")));
  if(gmailSpam !== undefined) p.appendChild(el("div", "meta", "Gmail: " + (gmailSpam ? "filtered as spam" : "delivered to inbox") + "   |   PhishLens: " + d.label));
  const vb = el("div", "vb"), ring = el("div", "ring"), C = 2 * Math.PI * 48;
  ring.innerHTML = '<svg width="112" height="112" viewBox="0 0 112 112"><circle class="bg" cx="56" cy="56" r="48"/><circle class="fg" cx="56" cy="56" r="48"/></svg>';
  const fg = ring.querySelector(".fg"); fg.style.stroke = COL(d.label); fg.style.strokeDasharray = C; fg.style.strokeDashoffset = C;
  const num = el("div", "num"), nb = el("b", "", "0"); num.append(nb, el("small", "", "RISK / 100")); ring.appendChild(num);
  const info = el("div"); info.appendChild(el("span", "v " + d.label, d.label)); info.appendChild(el("p", "", d.why_label)); vb.append(ring, info); p.appendChild(vb);
  requestAnimationFrame(() => requestAnimationFrame(() => { fg.style.strokeDashoffset = C * (1 - d.risk / 100); count(nb, d.risk, 1200); }));

  sec(p, "Why this score - " + d.signals.length + " signal" + (d.signals.length === 1 ? "" : "s") + " found");
  if(!d.signals.length) p.appendChild(el("div", "bx", "No rule-based warning signs found in the sender, text or links."));
  d.signals.forEach((s, i) => {
    const c = el("div", "sig" + (s.points < 0 ? " good" : "")); c.style.animationDelay = (0.2 + i * 0.1) + "s";
    const h = el("div", "h"); h.append(el("span", "", s.title), el("span", "pts", (s.points > 0 ? "+" : "") + s.points));
    const bar = el("div", "bar"), f = el("i"); bar.appendChild(f);
    c.append(h, bar, el("div", "", s.reason), el("div", "why", s.explain)); p.appendChild(c); if(s.points < 0) f.style.background = "#3fb950"; setTimeout(() => f.style.width = Math.min(100, Math.abs(s.points) / 30 * 100) + "%", 300 + i * 100);
  });

  sec(p, "Score calculation");
  const calc = el("div", "bx"); calc.appendChild(el("div", "", d.formula));
  const hasML = Object.keys(d.ml_probs).length;
  [["Rule engine", d.rule_score]].concat(hasML ? [["ML maliciousness", d.ml_risk]] : []).forEach(([n, v]) => {
    calc.appendChild(el("div", "sub", n + ": " + v + " / 100")); const b = el("div", "bar"), f = el("i"); f.style.background = COL(d.label); b.appendChild(f); calc.appendChild(b); setTimeout(() => f.style.width = v + "%", 450);
  });
  if(hasML) calc.appendChild(el("div", "sub", "Model confidence: " + Object.entries(d.ml_probs).map(([k, v]) => k + " " + Math.round(v * 100) + "%").join("  |  ")));
  p.appendChild(calc);

  sec(p, "Links analysed (" + d.url_details.length + ")");
  if(!d.url_details.length) p.appendChild(el("div", "bx", "No links found."));
  d.url_details.forEach(u => {
    const b = el("div", "url"); b.appendChild(el("span", "mono", u.url)); b.appendChild(document.createElement("br"));
    if(u.flags.length) u.flags.forEach(f => b.appendChild(el("span", "chip", f))); else b.appendChild(el("span", "chip ok", "no issues found"));
    p.appendChild(b);
  });
  sec(p, "Sender"); p.appendChild(el("div", "bx", "From: " + (d.sender || "unknown") + "\nDomain: " + (d.sender_domain || "unknown") + "\nReply-To: " + (d.reply_to || "same as sender") + "\nAuthentication: " + (Object.keys(d.authentication || {}).length ? Object.entries(d.authentication).map(([k, v]) => k.toUpperCase() + " " + v).join(" | ") : "not available (pasted / demo email)")));
  sec(p, "Recommended action"); p.appendChild(el("div", "bx advice", d.advice));
  openPanel();
  fetch("/log", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({subject: d.subject || "(pasted)", label: d.label, risk: d.risk})}).then(hist);
}

/* ---------- connect panel: quick App Password + optional Google OAuth (admin) ---------- */
function openConnect(oauthOpen){
  const p = $("panel"); p.innerHTML = ""; const x = el("button", "ghost close", "Close"); x.onclick = closeDetail; p.appendChild(x);
  p.appendChild(el("h2", "", "Connect your Gmail")); p.appendChild(el("div", "meta", "Read-only. Emails are analysed on this machine; the password is kept in memory only."));
  const em = el("input"); em.type = "email"; em.placeholder = "you@gmail.com"; em.autocomplete = "off";
  const pw = el("input"); pw.type = "password"; pw.placeholder = "16-letter app password"; pw.autocomplete = "off";
  const err = el("div", "err"), go = el("button", "full", "Connect");
  const how = el("ol", "how"); how.innerHTML = '<li>Turn on 2-Step Verification in your Google account</li><li>Open <a href="https://myaccount.google.com/apppasswords" target="_blank">myaccount.google.com/apppasswords</a>, create one named PhishLens</li><li>Paste the 16-letter code above</li>';
  async function submit(){
    err.textContent = ""; go.textContent = "Connecting..."; go.disabled = true;
    const r = await fetch("/gmail/imap", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({email: em.value, password: pw.value})});
    const d = await r.json(); go.textContent = "Connect"; go.disabled = false;
    if(!r.ok){ err.textContent = d.error; return; } closeDetail(); gstatus();
  }
  go.onclick = submit; pw.onkeydown = e => { if(e.key === "Enter") submit(); };
  p.append(em, pw, go, err, how);
  // Google OAuth (needs one-time admin setup)
  const det = el("details"); det.open = !!oauthOpen; det.appendChild(el("summary", "", configured ? "Use Google sign-in (OAuth) instead" : "Use Google sign-in (OAuth) instead - one-time admin setup"));
  if(configured){ const b = el("button", "full ghost", "Sign in with Google"); b.onclick = () => location.href = "/gmail/login"; det.appendChild(b); }
  else {
    [["Create project + enable Gmail API", "https://console.cloud.google.com/apis/library/gmail.googleapis.com", "Create a project named PhishLens, then click Enable."],
     ["Consent screen", "https://console.cloud.google.com/apis/credentials/consent", "External; add every Gmail that will sign in under Test users."],
     ["OAuth client", "https://console.cloud.google.com/apis/credentials", "Web application, redirect URI http://127.0.0.1:5000/gmail/callback, then download the JSON and drop it below."]
    ].forEach(([t, url, d], i) => { const c = el("div", "sig"); c.style.opacity = 1; const h = el("div", "h"); const a = el("a", "", "Open"); a.href = url; a.target = "_blank"; h.append(el("span", "", (i + 1) + ". " + t), a); c.append(h, el("div", "why", d)); det.appendChild(c); });
    const dz = el("div", "dz"); dz.innerHTML = "<b>Drop the downloaded JSON here</b><small>or click to choose the file</small>";
    const inp = el("input"); inp.type = "file"; inp.accept = ".json"; inp.hidden = true; const e2 = el("div", "err");
    async function send(f){ e2.textContent = ""; const r = await fetch("/gmail/setup", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({content: await f.text()})});
      const d = await r.json(); if(!r.ok){ e2.textContent = d.error; return; } dz.innerHTML = "<b>Saved. Opening Google sign-in...</b>"; setTimeout(() => location.href = "/gmail/login", 700); }
    dz.onclick = () => inp.click(); inp.onchange = () => inp.files[0] && send(inp.files[0]);
    dz.ondragover = e => { e.preventDefault(); dz.classList.add("over"); }; dz.ondragleave = () => dz.classList.remove("over");
    dz.ondrop = e => { e.preventDefault(); dz.classList.remove("over"); e.dataTransfer.files[0] && send(e.dataTransfer.files[0]); };
    det.append(dz, inp, e2);
  }
  p.appendChild(det); openPanel(); setTimeout(() => em.focus(), 50);
}
function connect(){ configured ? location.href = "/gmail/login" : openConnect(true); }
function quick(){ openConnect(false); }

/* ---------- pasted email + history ---------- */
async function run(){
  const r = await fetch("/analyze", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({email: $("email").value})});
  const d = await r.json(); if(!r.ok){ alert(d.error); return; } openDetail(d);
}
async function hist(){
  const d = await (await fetch("/history")).json(); const t = $("hist"); t.innerHTML = "";
  d.forEach(r => { const tr = t.insertRow(); tr.insertCell().textContent = r.ts; tr.insertCell().textContent = r.subject;
    const v = tr.insertCell(); v.appendChild(el("span", "v " + r.label, r.label)); tr.insertCell().textContent = r.risk; });
}

/* ---------- inbox ---------- */
function stats(list){
  const n = list.length, c = l => list.filter(m => m.result.label === l).length, avg = n ? list.reduce((a, m) => a + m.result.risk, 0) / n : 0;
  const cnt = {PHISHING: c("PHISHING"), SPAM: c("SPAM"), LEGITIMATE: c("LEGITIMATE")};
  count($("s-total"), n); count($("s-phish"), cnt.PHISHING); count($("s-spam"), cnt.SPAM); count($("s-legit"), cnt.LEGITIMATE);
  const col = avg < 30 ? "#3fb950" : avg < 60 ? "#d29922" : "#f85149"; const gf = $("gfg"); gf.style.stroke = col; gf.style.strokeDashoffset = 100 - avg;
  count($("g-val"), avg); $("g-lbl").textContent = !n ? "NO DATA" : avg < 30 ? "LOW" : avg < 60 ? "ELEVATED" : "HIGH"; $("g-lbl").style.color = col;
  const g = $("dsegs"); g.innerHTML = ""; let cum = 0;
  [["PHISHING", "#f85149"], ["SPAM", "#d29922"], ["LEGITIMATE", "#3fb950"]].forEach(([k, cl]) => { if(!cnt[k]) return;
    const pct = cnt[k] / n * 100, ci = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    ci.setAttribute("cx", 50); ci.setAttribute("cy", 50); ci.setAttribute("r", 38); ci.setAttribute("pathLength", 100); ci.style.stroke = cl;
    ci.style.strokeDasharray = "0 100"; ci.style.strokeDashoffset = -cum; g.appendChild(ci); const w = Math.max(0, pct - 1.2);
    requestAnimationFrame(() => requestAnimationFrame(() => ci.style.strokeDasharray = w + " " + (100 - w))); cum += pct; });
}
async function gstatus(){
  const d = await (await fetch("/gmail/status")).json(); configured = d.configured;
  $("gstatus").textContent = d.connected ? d.email : "Not signed in"; $("dot").className = d.connected ? "on" : "";
  $("gconnect").hidden = d.connected; $("gquick").hidden = d.connected; $("glogout").hidden = !d.connected; $("gbox").hidden = !d.connected;
  if(d.connected){ showApp(true); gload($("gbox").value); } else showApp(false);
}
async function gload(box){
  showApp(true); const tb = $("rows"); tb.innerHTML = ""; $("empty").hidden = true; $("scan").hidden = false;
  for(let i = 0; i < 5; i++){ const tr = tb.insertRow(); tr.className = "skel"; const td = tr.insertCell(); td.colSpan = 5; td.appendChild(el("div")); }
  const r = await fetch("/gmail/messages?box=" + box); const d = await r.json(); tb.innerHTML = ""; $("scan").hidden = true;
  if(!r.ok){ $("empty").hidden = false; $("empty").textContent = d.error; return; }
  if(!d.length){ $("empty").hidden = false; $("empty").textContent = "No emails in this folder."; }
  stats(d);
  d.forEach((m, i) => {
    const res = m.result, tr = tb.insertRow(); tr.style.animationDelay = (i * 0.05) + "s"; tr.onclick = () => openDetail(res, m.gmail_spam);
    const s = tr.insertCell(); s.appendChild(el("div", "ell", m.from || "unknown")); s.firstChild.style.maxWidth = "220px";
    const sj = tr.insertCell(); sj.appendChild(el("div", "ell", m.subject)); sj.appendChild(el("div", "sub ell", m.snippet));
    const g = tr.insertCell(); g.className = "hm sub"; g.textContent = m.gmail_spam ? "Spam" : "Inbox";
    tr.insertCell().appendChild(el("span", "v " + res.label, res.label));
    const rk = el("div", "rk"), n = el("b", "", "0"), mini = el("div", "mini"), f = el("i"); f.style.background = COL(res.label); mini.appendChild(f); rk.append(n, mini); tr.insertCell().appendChild(rk);
    setTimeout(() => { count(n, res.risk, 800); f.style.width = res.risk + "%"; }, 120 + i * 50);
  });
}
async function glogout(){ await fetch("/gmail/logout", {method: "POST"}); $("rows").innerHTML = ""; stats([]); gstatus(); }
hist(); gstatus();
