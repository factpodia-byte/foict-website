"""Builds the FOICT static site into the repo root. Client details live in client.json. Run: python3 build.py"""
import datetime, hashlib, html, json, pathlib, re, sys

OUT = pathlib.Path(__file__).parent  # site lives at repo root
C = json.loads((OUT / "client.json").read_text(encoding="utf-8"))
DOMAIN = C["domain"].rstrip("/")
TODAY = datetime.date.today().isoformat()
VER = hashlib.sha256(b"".join((OUT / "assets" / f).read_bytes() for f in ("site.js", "style.css", "fonts.css"))).hexdigest()[:10]  # cache-buster
e = lambda v: html.escape(str(v), quote=True)

# Launch gate: these must be filled before "launch": true is accepted (it also lifts the noindex header).
NEEDED = ["legal_name", "address", "jurisdiction_city", "refund_days", "email", "lead_endpoint", "guarantee_remedy", "legal_reviewed"]
MISSING = [k for k in NEEDED if not C[k]] + ([] if C["phone"] or C["whatsapp"] else ["phone or whatsapp"]) + (["domain"] if "vercel.app" in DOMAIN else [])
if C["launch"] and MISSING:
    sys.exit("Cannot launch. Still missing in client.json: " + ", ".join(MISSING))
F = C["founder"]

CONTACTS = [(k, v, h) for k, v, h in [
    ("Phone", C["phone"], "tel:" + re.sub(r"\s", "", C["phone"])),
    ("WhatsApp", C["whatsapp"] and "+" + C["whatsapp"], "https://wa.me/" + C["whatsapp"]),
    ("Email", C["email"], "mailto:" + C["email"]),
    ("Office", C["address"], ""),
    ("LinkedIn", C["linkedin"] and "FOICT on LinkedIn", C["linkedin"]),
    ("Hours", C["hours"], "")] if v]
FOOT_CONTACTS = "".join(f'<li><a href="{e(h)}" rel="noopener">{k}: {e(v)}</a></li>' if h else f"<li><span>{e(v)}</span></li>" for k, v, h in CONTACTS)
CARDS = "".join(f'<div class="ccard"><small>{k}</small>' + (f'<a href="{e(h)}" rel="noopener">{e(v)}</a>' if h else f'<span class="v">{e(v)}</span>') + "</div>" for k, v, h in CONTACTS)
# public settings the page script needs; nothing secret belongs here
CFG = json.dumps({"phone": C["phone"], "whatsapp": C["whatsapp"], "email": C["email"], "endpoint": C["lead_endpoint"], "payLink": C["razorpay_link"], "bookLink": C["booking_link"], "cfAnalytics": C["cloudflare_analytics_token"]}, ensure_ascii=False).replace("<", "\\u003c")

NAV = [("index.html", "Home"), ("solutions.html", "Solutions"), ("programme.html", "90-Day Promise"), ("about.html", "About"), ("faq.html", "FAQ"), ("contact.html", "Contact")]

LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="9" fill="#f89003"/><path d="M8 29 L18 19 L23 24 L32 11" fill="none" stroke="#16132e" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><path d="M26 11h6v6" fill="none" stroke="#16132e" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>'

ORG = {
    "@context": "https://schema.org", "@type": "ProfessionalService", "name": "FOICT",
    "alternateName": "Finding Opportunities in Changing Times",
    "description": "Growth consultancy for owner-led Indian businesses with ₹10 crore+ turnover: ABC talent segmentation, skill gap training and a 360° balanced scorecard in a 90-day programme.",
    "url": DOMAIN + "/", "areaServed": "IN", "logo": DOMAIN + "/assets/foict-logo.png",
    **({"telephone": C["phone"]} if C["phone"] else {}), **({"email": C["email"]} if C["email"] else {}), **({"address": C["address"]} if C["address"] else {}), **({"sameAs": [C["linkedin"]]} if C["linkedin"] else {}),
}


def crumb_ld(file, title):
    if file in ("index.html", "404.html"):
        return ""
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": title, "item": DOMAIN + "/" + file.removesuffix(".html")}]}
    return '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"


def head(file, title, desc):
    url = DOMAIN + "/" + ("" if file == "index.html" else file.removesuffix(".html"))
    full = title if file == "index.html" else f"{title} | FOICT"
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">{'<base href="/">' if file == "404.html" else ""}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="claude:search" content="FOICT growth consultancy website page: {title}. A multi-page site for a consultancy serving ₹10 crore+ Indian businesses, with the FOICT spectrum logo, deep indigo and orange, and serif headlines.">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="FOICT"><meta property="og:title" content="{full}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#16132e">
<link rel="icon" href="assets/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="assets/favicon-192.png">
<link rel="manifest" href="manifest.webmanifest">
<script type="speculationrules">{{"prerender":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
<link rel="preload" href="assets/fonts/source-serif-4-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/lato-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/fonts.css?v={VER}">
<link rel="stylesheet" href="assets/style.css?v={VER}">
<script type="application/ld+json">{json.dumps(ORG, ensure_ascii=False)}</script>{crumb_ld(file, title)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"></div>
"""


def header(file):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == file else ""}>{t}</a>' for h, t in NAV)
    return f"""<header class="top">
  <div class="bar">
    <a class="logo" href="index.html"><img src="assets/foict-logo.webp" alt="FOICT" width="879" height="494"><span class="tag">We create the power of <b>unfair advantage</b> in business.</span></a>
    <button class="menu" id="menuBtn" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">{links}<a class="btn pri" href="eligibility.html"{" aria-current=\"page\"" if file == "eligibility.html" else ""}>Eligibility</a></nav>
  </div>
</header>
<div class="strip"><b>We charge for guaranteed results.</b> Therefore we strictly choose clients by their commitment to succeed. <a href="programme.html#guarantee">90-Day Promise</a></div>
<main id="main">
"""


CTA = """<section class="cta band tight"><div class="wrap"><div><h2>Want to build a ₹100 crore business?</h2><p>If business growth and profitability are your challenges, talk to us. The eligibility check takes about two minutes.</p></div><a class="btn ink" href="eligibility.html">Check Eligibility</a></div></section>
"""

FOOT = f"""</main>
<footer class="foot">
  <div class="cols">
    <div class="about">
      <a class="flogo" href="index.html"><img src="assets/foict-logo.webp" alt="FOICT" width="879" height="494" loading="lazy"></a>
      <p>Finding Opportunities in Changing Times. We create the power of unfair advantage in business for owner-led companies across India.</p>
    </div>
    <div><p class="fh">Explore</p><ul><li><a href="solutions.html">Solutions</a></li><li><a href="programme.html">90-Day Promise</a></li><li><a href="diagnostic.html">Free growth check</a></li><li><a href="about.html">About</a></li><li><a href="faq.html">FAQ</a></li><li><a href="eligibility.html">Check eligibility</a></li></ul></div>
    <div><p class="fh">Contact</p><ul><li><a href="contact.html">Contact FOICT</a></li>{FOOT_CONTACTS}</ul></div>
    <div><p class="fh">Legal</p><ul><li><a href="privacy.html">Privacy policy</a></li><li><a href="terms.html">Terms of use</a></li><li><a href="refund-policy.html">Refund policy</a></li></ul></div>
  </div>
  <div class="base"><span>© <span data-year></span> FOICT. All rights reserved.</span><span>Maintained by <a href="https://ampexweb.com" target="_blank" rel="noopener nofollow">AmpexWeb</a></span></div>
</footer>
<script type="application/json" id="cfg">{CFG}</script>
<script src="assets/site.js?v={VER}" defer></script>
</body>
</html>
"""


def phero(crumb, h1, lead, stats=None):
    side = ""
    if stats:
        side = '<div class="pstat">' + "".join(f"<div><b>{b}</b><span>{s}</span></div>" for b, s in stats) + "</div>"
    return f"""<section class="phero"><div class="wrap"><div><p class="crumbs"><a href="index.html">Home</a> / {crumb}</p><h1>{h1}</h1><p class="lead">{lead}</p></div>{side}</div></section>
"""


ICONS = {
    "ship": '<svg class="ico" viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="12" fill="#16132e"/><path d="M10 36h36l-6 8H16z" fill="#f89003"/><path d="M28 12v22M28 14l10 16H28" fill="none" stroke="#fff" stroke-width="2.5"/><circle cx="44" cy="14" r="3" fill="#e5141e"/></svg>',
    "plane": '<svg class="ico" viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="12" fill="#16132e"/><path d="M8 30l22-6 16-12 2 4-12 14-6 14-4-2 2-10-16 2z" fill="#f89003"/><path d="M14 40h10M30 44h12" stroke="#fff" stroke-width="2.5" stroke-dasharray="3 3"/></svg>',
    "bars": '<svg class="ico" viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="12" fill="#16132e"/><path d="M12 40h10V30H12zM24 40h10V22H24zM36 40h10V12H36z" fill="#f89003"/><path d="M10 44h36" stroke="#fff" stroke-width="2.5"/></svg>',
}

TOOLS = """<ol class="tools">
  <li><span>ABC</span><div><h3>ABC Talent Segmentation</h3><p>Map every role: who carries the business, who can grow into more, and who is holding it back.</p></div></li>
  <li><span>GAP</span><div><h3>Skill Gap Analysis and Training</h3><p>Compare what your people can do today with what your growth plan needs, then train for the gap.</p></div></li>
  <li><span>360°</span><div><h3>360° Balanced Scorecard</h3><p>Every outcome gets an owner and a weekly number, tracked against your Day 1 baseline.</p></div></li>
</ol>"""

PHASES = """<div class="phases">
  <div class="ph"><small>Day 1</small><h3>Assess</h3><p>Audit roles and bottlenecks. Agree the KPIs and record your baseline.</p>{a}</div>
  <div class="ph"><small>Phase 2</small><h3>Prioritise</h3><p>Rank the gaps by profit impact and name an owner for each.</p>{b}</div>
  <div class="ph"><small>Phase 3</small><h3>Implement</h3><p>Train, restructure roles and run the scorecard every week.</p>{c}</div>
  <div class="ph"><small>Day 90</small><h3>Review</h3><p>Compare every KPI with Day 1 and plan the next 90 days.</p>{d}</div>
</div>"""

GALLUP = '<p class="src">Source: <a href="https://www.gallup.com/workplace/705650/state-global-workplace-india-country-level-data.aspx" rel="noopener">Gallup, State of the Global Workplace 2026, India</a>. Three-year rolling averages; data collected in 2025.</p>'


# ---------- animated scenes: code-drawn SVG, plays like a GIF at a fraction of the weight ----------
import random
_r = random.Random(7)
STARS = "".join(f'<circle class="twk" style="animation-delay:{_r.random()*3:.2f}s" cx="{_r.randint(10,590)}" cy="{_r.randint(10,150)}" r="{_r.choice([1,1.2,1.6])}" fill="#fff"/>' for _ in range(42))
WAVE = "".join(f"Q{x+30},{-6} {x+60},0 T{x+120},0 " for x in range(0, 960, 120))

SHIP_SCENE = f"""<div class="scene" role="img" aria-label="Animated scene: a ship at night unseen until a lighthouse beam sweeps across and lights it up">
<svg viewBox="0 0 600 360" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="sky1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0a1c"/><stop offset="1" stop-color="#221d45"/></linearGradient>
<linearGradient id="beam1" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#f89003" stop-opacity=".75"/><stop offset="1" stop-color="#f89003" stop-opacity="0"/></linearGradient>
<linearGradient id="sea1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#191540"/><stop offset="1" stop-color="#0b0a1c"/></linearGradient></defs>
<rect width="600" height="360" fill="url(#sky1)"/>{STARS}
<circle cx="88" cy="70" r="20" fill="#fff4d6"/><circle cx="97" cy="64" r="18" fill="#0a221d"/>
<path class="beam" d="M500 118 L-40 40 L-40 230 Z" fill="url(#beam1)" opacity=".55"/>
<path d="M430 360 L470 236 Q500 214 560 222 L600 240 L600 360Z" fill="#100e25"/>
<path d="M490 230 L496 128 L512 128 L518 230Z" fill="#fcfbff"/><path d="M493 190h22v10h-22zM494 156h20v9h-20z" fill="#e5141e"/>
<rect x="492" y="108" width="24" height="20" rx="3" fill="#16132e" stroke="#f89003" stroke-width="2"/><circle cx="504" cy="118" r="6" fill="#f89003"/><path d="M488 108h32l-16-12z" fill="#fcfbff"/>
<rect y="262" width="600" height="98" fill="url(#sea1)"/>
<g class="bob"><g transform="translate(150 214)">
<path d="M0 30 L170 30 L150 58 L18 58 Z" fill="#fcfbff"/><path d="M0 30 L170 30 L166 36 L3 36Z" fill="#f89003"/>
<rect x="44" y="6" width="74" height="24" rx="3" fill="#dcd8f2"/><rect x="62" y="-10" width="40" height="16" rx="2" fill="#dcd8f2"/>
<path d="M81 -10 V-46 M81 -40 L112 -22" stroke="#dcd8f2" stroke-width="3" fill="none"/>
<g class="glow">{"".join(f'<rect x="{52+i*16}" y="13" width="9" height="8" rx="1.5" fill="#ffd66b"/>' for i in range(4))}</g>
<path d="M0 58 Q85 66 170 58" stroke="#f89003" stroke-width="2" fill="none" opacity=".3"/></g></g>
<g class="waves"><path d="M0 0 {WAVE}" transform="translate(0 270)" fill="none" stroke="#8e89b0" stroke-width="2" opacity=".5"/></g>
<g class="waves b"><path d="M0 0 {WAVE}" transform="translate(-60 300)" fill="none" stroke="#8e89b0" stroke-width="2" opacity=".35"/></g>
<g class="waves"><path d="M0 0 {WAVE}" transform="translate(-30 332)" fill="none" stroke="#8e89b0" stroke-width="2" opacity=".25"/></g>
</svg><span class="cap" aria-hidden="true">Visibility turns the light on</span></div>"""

def _part(dx, dy, delay, body):
    return f'<g class="part" style="--dx:{dx}px;--dy:{dy}px;animation-delay:{delay}s">{body}</g>'

BUILD_SCENE = f"""<div class="scene" role="img" aria-label="Animated scene: an aeroplane in flight while its wings, engines, tail and landing gear are fitted piece by piece">
<svg viewBox="0 0 600 360" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="sky2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#221d45"/><stop offset="1" stop-color="#2d2760"/></linearGradient></defs>
<rect width="600" height="360" fill="url(#sky2)"/>
<g class="cloud" opacity=".22"><ellipse cx="0" cy="70" rx="70" ry="16" fill="#fff"/><ellipse cx="30" cy="60" rx="40" ry="14" fill="#fff"/></g>
<g class="cloud b" opacity=".16"><ellipse cx="0" cy="290" rx="90" ry="18" fill="#fff"/></g>
<g class="cloud" style="animation-delay:-8s" opacity=".14"><ellipse cx="0" cy="200" rx="60" ry="12" fill="#fff"/></g>
<g class="bob"><g transform="translate(300 180)">
<path d="M-170 0 Q-180 -18 -150 -20 L150 -16 Q190 -12 196 0 Q190 12 150 16 L-150 20 Q-180 18 -170 0Z" fill="#fcfbff"/>
{"".join(f'<circle cx="{-110+i*26}" cy="-2" r="3.5" fill="#8e89b0"/>' for i in range(9))}
<path d="M168 -7 Q184 -6 188 0 L168 0Z" fill="#16132e"/>
{_part(-120,-140,0,'<path d="M-20 -16 L-90 -120 L-58 -120 L50 -16Z" fill="#dcd8f2"/><circle class="spark" cx="10" cy="-16" r="6" fill="#f89003"/>')}
{_part(-120,140,.6,'<path d="M-20 16 L-90 120 L-58 120 L50 16Z" fill="#dcd8f2"/><circle class="spark" cx="10" cy="16" r="6" fill="#f89003"/>')}
{_part(160,-120,1.2,'<rect x="-62" y="-84" width="44" height="16" rx="8" fill="#f89003"/><circle class="spark" cx="-40" cy="-76" r="6" fill="#fff"/>')}
{_part(160,120,1.8,'<rect x="-62" y="68" width="44" height="16" rx="8" fill="#f89003"/><circle class="spark" cx="-40" cy="76" r="6" fill="#fff"/>')}
{_part(-200,-40,2.4,'<path d="M-150 -16 L-188 -64 L-166 -64 L-124 -16Z" fill="#dcd8f2"/>')}
{_part(0,140,3,'<path d="M30 20 v18 M24 40 h12 M-80 20 v18 M-86 40 h12" stroke="#e5141e" stroke-width="4" stroke-linecap="round"/>')}
</g></g>
<g opacity=".5">{"".join(f'<line class="trailm" x1="{40-i*6}" x2="{120-i*6}" y1="{172+i*8}" y2="{172+i*8}" stroke="#f89003" stroke-width="2"/>' for i in range(3))}</g>
</svg><span class="cap" aria-hidden="true">Fitting parts without landing</span></div>"""

SCALE_SCENE = f"""<div class="scene" role="img" aria-label="Animated scene: a small aircraft growing into a large airliner">
<svg viewBox="0 0 600 360" preserveAspectRatio="xMidYMid meet">
<rect width="600" height="360" fill="#16132e"/>
{"".join(f'<line x1="0" x2="600" y1="{y}" y2="{y}" stroke="#ffffff0d"/>' for y in range(40,360,40))}
<g class="cloud b" opacity=".14"><ellipse cx="0" cy="80" rx="80" ry="16" fill="#fff"/></g>
<g class="grow"><g transform="translate(300 190)">
<path d="M-200 0 Q-212 -22 -176 -24 L180 -20 Q230 -14 236 0 Q230 14 180 20 L-176 24 Q-212 22 -200 0Z" fill="#fcfbff"/>
<path d="M-30 -20 L-110 -140 L-70 -140 L60 -20Z M-30 20 L-110 140 L-70 140 L60 20Z" fill="#dcd8f2"/>
<path d="M-176 -20 L-218 -74 L-192 -74 L-146 -20Z" fill="#dcd8f2"/>
<rect x="-74" y="-100" width="46" height="18" rx="9" fill="#f89003"/><rect x="-74" y="82" width="46" height="18" rx="9" fill="#f89003"/>
{"".join(f'<circle cx="{-140+i*30}" cy="-2" r="4" fill="#8e89b0"/>' for i in range(10))}
<path d="M196 -8 Q218 -6 222 0 L196 0Z" fill="#16132e"/></g></g>
</svg><span class="cap" aria-hidden="true">Small aircraft to airliner</span></div>"""

PAGES = {}

def founder_block(text, cls):
    return f'''<div class="{cls}">
    <img class="fphoto" src="{e(F["photo"])}" alt="{e(F["name"])}, founder of FOICT" width="640" height="800" loading="lazy">
    <div>{text}</div>
  </div>'''

HAS_FOUNDER = bool(F["name"] and F["photo"] and F["bio"])
FOUNDER_HOME = f"""<section class="band"><div class="wrap">{founder_block(f'<h2>Why FOICT charges for results</h2><p class="lead">{e(F["note"])}</p><p style="margin-top:14px"><b>{e(F["name"])}</b>, Founder</p><div class="ctas"><a class="btn line" href="about.html">About FOICT</a></div>', "founder-note")}</div></section>
""" if HAS_FOUNDER and F["note"] else ""

WORK = """<ul class="fit"><li><span><b>Measured, not opinion.</b> Every recommendation is tied to a KPI on your scorecard.</span></li><li><span><b>People first.</b> Growth stalls in roles and skills long before it shows in the P&amp;L.</span></li><li><span><b>Owner accountable.</b> You stay in the cockpit. We build the crew and the instruments.</span></li><li><span><b>150+ frameworks.</b> Proven tools chosen for your situation, not one template for everyone.</span></li></ul>"""
ABOUT_LEFT = founder_block(f'<p class="kick">Founder</p><h2 style="font-size:32px">{e(F["name"])}</h2><p class="lead" style="font-size:17px">{e(F["bio"])}</p>', "founder") if HAS_FOUNDER else '<div><h2>How we work</h2><p class="lead">You agree the measures on Day 1. We review them with your managers every week until Day 90.</p><div class="ctas"><a class="btn line" href="programme.html">See the 90-Day Promise</a></div></div>'

def case_card(i, c):
    rows = "".join(f"<dt>{t}</dt><dd>{e(c[k])}</dd>" for k, t in [("before", "Before"), ("changed", "What changed"), ("after", "After 90 days"), ("quote", "In the owner's words")] if c.get(k))
    return f'<article class="case"><p class="kick">Case study {i}</p><h3>{e(c["title"])}</h3><dl>{rows}</dl></article>'

if C["cases"]:
    RESULTS = '<div class="sec-head"><h2>Results from real engagements</h2><p class="lead">Each case shows the Day 1 baseline and what changed.</p></div><div class="grid3">' + "".join(case_card(i, c) for i, c in enumerate(C["cases"], 1)) + "</div>"
else:
    RESULTS = """<div class="grid2 center"><div><p class="kick">Reported FOICT example</p><h2>A stalled SAP rollout, finished within a month</h2></div>
  <div><p class="lead">The rollout stalled for six additional months. After its milestones were added to the responsible teams' KRAs and KPIs, it finished within one month.</p><p style="margin-top:14px"><a href="solutions.html">See what gets measured, and why it matters</a></p></div></div>"""
ABOUT_BODY = f"""
<section class="band"><div class="wrap grid2">
  {ABOUT_LEFT}
  <div>{"<h3>How we work</h3>" if HAS_FOUNDER else ""}{WORK}</div>
</div></section>

<section class="band sage" id="results"><div class="wrap">
  {RESULTS}
</div></section>
"""

# ---------------- HOME ----------------
# ===== Story components (client's own narrative, Dec 2026 prototype) =====
TREND = """<details class="trend">
  <summary>See the trend and what it means for your business</summary>
  <div class="trend-in">
    <h3>Engagement fell 10 points from 2022 to 2025</h3>
    <div class="tbars">
      <div><span>2022</span><i><b style="width:33%"></b></i><span>33%</span></div>
      <div><span>2023</span><i><b style="width:32%"></b></i><span>32%</span></div>
      <div><span>2024</span><i><b style="width:30%"></b></i><span>30%</span></div>
      <div><span>2025</span><i><b class="low" style="width:23%"></b></i><span>23%</span></div>
    </div>
    <p class="src">Gallup, % engaged in India, three-year rolling averages.</p>
    <h3>FOICT's perspective</h3>
    <p>Agree on what to measure, give it an owner and discuss the result in performance reviews. If performance affects recognition or pay, explain how. This is FOICT's perspective, not a causal finding from Gallup.</p>
    <div class="grid2 ex">
      <article class="excard"><p class="kick">Reported FOICT example</p><h3>SAP rollout</h3><p>The rollout stalled for six additional months. After its milestones were added to the responsible teams' KRAs and KPIs, it finished within one month.</p></article>
      <article class="excard"><p class="kick">Illustrative example</p><h3>A college teaching team</h3><p>If part of teacher pay is tied to student outcomes, define the measure in advance. Learning progress from a baseline tells you more than raw exam scores alone.</p></article>
    </div>
  </div>
</details>"""

ENGAGE = f"""<div class="engage">
  <div class="dots" id="dots" role="img" aria-label="100 squares: 23 engaged, 59 not engaged, 18 actively disengaged"></div>
  <div>
    <div class="key">
      <div><b style="color:#2f9e44" data-n="23" data-s="%">23%</b><span>Engaged</span></div>
      <div><b style="color:#6b6790" data-n="59" data-s="%">59%</b><span>Not engaged</span></div>
      <div><b style="color:#c8101a" data-n="18" data-s="%">18%</b><span>Actively disengaged</span></div>
    </div>
    {GALLUP}
  </div>
</div>"""

TOOLS3 = """<ol class="tools3">
  <li><span>01</span><h3>ABC Talent Segmentation</h3><p>Understand the capabilities and potential already on your team.</p></li>
  <li><span>02</span><h3>Skill Gap Analysis and Training</h3><p>Find the skills your growth plan needs and build them.</p></li>
  <li><span>03</span><h3>360° Balanced Scorecard</h3><p>Give outcomes an owner and track progress weekly.</p></li>
</ol>"""

PHASEX = """<div class="phx" id="phx">
  <input type="range" id="phxRange" min="0" max="3" step="1" value="0" aria-label="Programme phase">
  <div class="phx-tabs" role="tablist" aria-label="Programme phases">
    <button role="tab" aria-selected="true" data-i="0"><small>Day 1</small><b>Assess</b></button>
    <button role="tab" aria-selected="false" data-i="1"><small>Phase 2</small><b>Prioritise</b></button>
    <button role="tab" aria-selected="false" data-i="2"><small>Phase 3</small><b>Implement</b></button>
    <button role="tab" aria-selected="false" data-i="3"><small>Day 90</small><b>Review</b></button>
  </div>
  <div class="phx-panel" role="tabpanel" aria-live="polite">
    <div class="phx-p" data-i="0"><div><h3>Baseline &amp; map</h3><p>Audit roles, spot bottlenecks and agree on baseline metrics.</p></div><div><h3>Day-1 baseline</h3><p>Document current performance so the team can compare it with Day 90.</p></div></div>
    <div class="phx-p" data-i="1" hidden><div><h3>Choose fixes</h3><p>Complete the ABC Talent Map and agree on the priority skills plan.</p></div><div><h3>ABC Talent Map</h3><p>See where to empower, coach, support or stretch team members.</p></div></div>
    <div class="phx-p" data-i="2" hidden><div><h3>Link &amp; assign</h3><p>Apply 3S ownership, name backups and coach skill gaps.</p></div><div><h3>Skills Action Plan</h3><p>Pair each priority gap with a named owner and a specific action.</p></div></div>
    <div class="phx-p" data-i="3" hidden><div><h3>Track &amp; sustain</h3><p>Compare Day-90 scorecard performance against the Day-1 baseline.</p></div><div><h3>360° Balanced Scorecard</h3><p>Compare weekly KPIs against the Day 1 baseline and decide which improvements to sustain.</p></div></div>
  </div>
  <p class="src">Intermediate timing is agreed at scope sign-off.</p>
</div>"""

FLOW = """<div class="flow" id="flow">
  <div class="flow-fig">
    <svg viewBox="0 0 220 220" role="img" aria-label="95% marketing and 5% sales">
      <circle cx="110" cy="110" r="80" fill="none" stroke="#f3f1fb" stroke-width="34"/>
      <circle class="seg-m" cx="110" cy="110" r="80" fill="none" stroke="#f89003" stroke-width="34" pathLength="100" stroke-dasharray="95 5" transform="rotate(-90 110 110)"/>
      <circle class="seg-s" cx="110" cy="110" r="80" fill="none" stroke="#7a0fd8" stroke-width="34" pathLength="100" stroke-dasharray="5 95" stroke-dashoffset="-95" transform="rotate(-90 110 110)"/>
      <text x="110" y="108" text-anchor="middle" font-family="Source Serif 4, Georgia, serif" font-weight="700" font-size="34" fill="#16132e">95/5</text>
      <text x="110" y="132" text-anchor="middle" font-family="Lato, sans-serif" font-size="13" fill="#57537a">marketing / sales</text>
    </svg>
    <div class="flow-tabs" role="tablist" aria-label="Revenue flow steps">
      <button role="tab" aria-selected="true" data-f="m">95% Marketing</button>
      <button role="tab" aria-selected="false" data-f="s">5% Sales</button>
    </div>
  </div>
  <div class="flow-panel" aria-live="polite">
    <div data-f="m"><p class="kick">95% Marketing</p><h3>Marketing creates demand</h3><p>Build credibility, improve market visibility and earn customer trust through organic channels without relying on paid advertising.</p><p class="tagline">Brand, trust and organic demand</p></div>
    <div data-f="s" hidden><p class="kick">5% Sales</p><h3>Sales converts demand</h3><p>The client's team engages customers, follows up on enquiries and closes business. FOICT helps identify missed opportunities in that process.</p><p class="tagline">Client-owned conversion</p><a class="btn line" href="contact.html">Discuss with FOICT</a></div>
  </div>
</div>"""

PROMISE = '''<section class="band dark" id="guarantee"><div class="wrap promise">
  <div class="seal" aria-hidden="true"><svg viewBox="0 0 200 200"><defs><path id="sealc" d="M100 100 m-74 0 a74 74 0 1 1 148 0 a74 74 0 1 1 -148 0"/><linearGradient id="sealg" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#56c150"/><stop offset=".3" stop-color="#f89003"/><stop offset=".55" stop-color="#f51823"/><stop offset=".78" stop-color="#01c3fe"/><stop offset="1" stop-color="#9701f9"/></linearGradient></defs>
    <circle cx="100" cy="100" r="96" fill="url(#sealg)"/><circle cx="100" cy="100" r="64" fill="#16132e"/><circle cx="100" cy="100" r="86" fill="none" stroke="#ffffff" stroke-opacity=".6" stroke-width="1.5" stroke-dasharray="3 5"/>
    <text font-family="Lato, sans-serif" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="#ffffff"><textPath href="#sealc">GUARANTEED RESULTS · AGREED ON DAY 1 · MEASURED WEEKLY · </textPath></text>
    <text x="100" y="98" text-anchor="middle" font-family="Source Serif 4, Georgia, serif" font-weight="700" font-size="34" fill="#ffffff">90</text>
    <text x="100" y="120" text-anchor="middle" font-family="Lato, sans-serif" font-weight="700" font-size="12" fill="#f89003">DAY PROMISE</text></svg></div>
  <div>
    <h2>We charge for guaranteed results.</h2>
    <p class="lead">Therefore we strictly choose clients by their commitment to succeed. Before we start, we put it in writing.</p>
    <ol class="pledge">
      <li><span><b>On Day 1</b> FOICT and the client agree on what to measure and who is responsible.</span></li>
      <li><span><b>Every week</b> we review progress against the Day 1 baseline together.</span></li>
      <li><span><b>Within the first 15 days</b>, if you're not satisfied, you can request a full refund under the agreed engagement terms.</span></li>
    </ol>
    %s
  </div>
</div></section>''' % (f'<p style="margin-top:16px"><b>If an agreed outcome is missed at Day 90:</b> {e(C["guarantee_remedy"])}</p>' if C["guarantee_remedy"] else "")

CHAPTERS = f'''<div class="chapters">
  <a class="chap ch-vis" href="solutions.html#visibility">{SHIP_SCENE}<p class="kick">01 · Brand visibility</p><h3>A ship that travels in the night is not seen by anyone.</h3><p>A strong business can still go unnoticed.</p></a>
  <a class="chap ch-ent" href="solutions.html#enterprise">{BUILD_SCENE}<p class="kick">02 · Build an enterprise</p><h3>Building an Enterprise is like Building an Aeroplane while flying.</h3><p>Generate revenue and improve profitability while you build.</p></a>
  <a class="chap ch-scale" href="solutions.html#scale">{SCALE_SCENE}<p class="kick">03 · Upgrade to scale</p><h3>What needs to change for the next stage of growth?</h3><p>From a small aircraft to Boeing- or Airbus-scale operations.</p></a>
</div>'''

HOME_T = ("FOICT | The SME Growth Consultancy",
 "FOICT creates the power of unfair advantage in business for Indian SMEs: a 90-day, results-guaranteed programme of talent segmentation, skills training and a 360° scorecard.")

PAGES["index.html"] = (HOME_T[0], HOME_T[1], f"""<section class="hero band"><div class="wrap">
  <div>
    <p class="kick">Foict, the SME growth consultancy</p>
    <h1>We create the power of <span class="accent">unfair advantage</span> in business.</h1>
    <p class="lead">If business growth and profitability are your challenges, talk to us.</p>
    <div class="ctas"><a class="btn pri" href="solutions.html">Explore Solutions</a><a class="btn ghost" href="eligibility.html">Check Eligibility</a></div>
    <p class="facts"><span><b>Built for SMEs</b></span><span><b data-n="150" data-s="+">150+</b> business frameworks</span><span><b>90-Day</b> Promise</span></p>
    <nav class="chips" aria-label="Solutions"><a class="chip ch-vis" href="solutions.html#visibility">Brand visibility</a><a class="chip ch-ent" href="solutions.html#enterprise">Build an enterprise</a><a class="chip ch-scale" href="solutions.html#scale">Upgrade to scale</a></nav>
  </div>
  <div class="climb" role="img" aria-label="Flight plan from a Day 1 baseline through Assess, Prioritise and Implement to a Day 90 review"><svg id="climb"></svg></div>
</div></section>

<section class="band"><div class="wrap">
  <div class="sec-head"><div><p class="kick">The problem</p><h2>Out of 100 employees</h2></div><p class="lead">Gallup's India figures put the problem in perspective: what happens when people don't engage with the work? Gallup estimates disengagement costs India about ₹32.7 trillion a year in lost productivity.</p></div>
  {ENGAGE}
  {TREND}
</div></section>

<section class="band sage"><div class="wrap grid2 center">
  <div>
    <p class="kick">The solution</p>
    <h2>What gets measured delivers results.</h2>
    <p class="lead">Growth is not an accident. It is engineered.</p>
    {TOOLS3}
    <div class="ctas"><a class="btn ink" href="programme.html">Explore the 90-Day Promise</a></div>
  </div>
  <div class="model" role="img" aria-label="The FOICT 90-Day Promise: ABC talent map, skills plan and 360 degree scorecard around a weekly review">
<svg viewBox="0 0 400 400">
<circle cx="200" cy="200" r="182" fill="none" stroke="#f89003" stroke-width="2" stroke-dasharray="4 10" class="spin"/>
<path d="M200 40 A160 160 0 0 1 338.6 280 L268.3 240 A80 80 0 0 0 200 120Z" fill="#16132e"/>
<path d="M338.6 280 A160 160 0 0 1 61.4 280 L131.7 240 A80 80 0 0 0 268.3 240Z" fill="#221d45"/>
<path d="M61.4 280 A160 160 0 0 1 200 40 L200 120 A80 80 0 0 0 131.7 240Z" fill="#2d2760"/>
<g stroke="#fcfbff" stroke-width="4"><line x1="200" y1="40" x2="200" y2="120"/><line x1="338.6" y1="280" x2="268.3" y2="240"/><line x1="61.4" y1="280" x2="131.7" y2="240"/></g>
<circle cx="200" cy="200" r="74" fill="#f89003"/>
<text x="200" y="192" text-anchor="middle" font-family="Source Serif 4, Georgia, serif" font-weight="700" font-size="22" fill="#16132e">90-Day</text>
<text x="200" y="218" text-anchor="middle" font-family="Source Serif 4, Georgia, serif" font-weight="700" font-size="22" fill="#16132e">Promise</text>
<g font-family="Lato, sans-serif" font-weight="700" fill="#fff" text-anchor="middle">
<text x="306" y="134" font-size="17">People</text><text x="306" y="154" font-size="13" font-weight="500" fill="#f89003">ABC map</text>
<text x="200" y="322" font-size="17">Measurement</text><text x="200" y="342" font-size="13" font-weight="500" fill="#f89003">360° scorecard</text>
<text x="94" y="134" font-size="17">Skills</text><text x="94" y="154" font-size="13" font-weight="500" fill="#f89003">Action plan</text>
</g>
</svg></div>
</div></section>

<section class="band"><div class="wrap">
  <div class="sec-head"><div><p class="kick">Solutions</p><h2>Three chapters of growth</h2></div><p class="lead">Every SME meets these three challenges on the way to ₹100 crore. Each chapter shows what changes, and how FOICT helps.</p></div>
  {CHAPTERS}
</div></section>

<section class="band sage"><div class="wrap">
  <div class="sec-head"><div><p class="kick">90-Day Promise</p><h2>What changes between Day 1 and Day 90?</h2></div><p class="lead">Three working tools, clear ownership and progress tracked against the starting baseline. Drag the timeline or choose a phase.</p></div>
  {PHASEX}
</div></section>

{PROMISE}

<section class="band sage"><div class="wrap">
  <div class="sec-head"><h2>Not a coach. Not a typical consultant.</h2><p class="lead">Owners usually ask how we're different. This is the honest answer.</p></div>
  <div class="scroll"><table class="cmp">
    <thead><tr><th><span class="sr">Compare</span></th><th>Typical consultant</th><th>Business coach</th><th class="us">FOICT</th></tr></thead>
    <tbody>
      <tr><th>How you pay</th><td>By the day or by the project</td><td>Monthly retainer or programme fee</td><td class="us">Fee tied to outcomes agreed on Day 1</td></tr>
      <tr><th>What you get</th><td>A report and recommendations</td><td>Advice, frameworks and accountability</td><td class="us">Three working tools your managers run</td></tr>
      <tr><th>Who does the work</th><td>Their team, then they leave</td><td>You, with guidance</td><td class="us">Your managers, with us beside them every week</td></tr>
      <tr><th>How progress is judged</th><td>The report is delivered</td><td>Your own sense of progress</td><td class="us">The same numbers every week, against Day 1</td></tr>
      <tr><th>If it isn't working</th><td>Fees already spent</td><td>Usually locked in</td><td class="us">Full refund in the first 15 days</td></tr>
    </tbody>
  </table></div>
  <p class="src">General comparison of common engagement models, not of any named firm.</p>
</div></section>

{FOUNDER_HOME}""" + CTA)

PAGES["solutions.html"] = ("Solutions: brand visibility, building an enterprise, upgrading to scale",
 "FOICT's solutions for Indian SMEs: brand visibility (95% marketing, 5% sales), building an enterprise while flying, and upgrading to scale.",
 phero("Solutions", "Out of 100 employees", "Gallup's India figures put the problem in perspective: what happens when people don't engage with the work?") + f"""
<section class="band"><div class="wrap">
  {ENGAGE}
  {TREND}
</div></section>

<section class="band sage"><div class="wrap grid2 center">
  <div><p class="kick">The solution</p><h2>What gets measured delivers results.</h2><p class="lead">Foict, the SME growth consultancy. Growth is not an accident. It is engineered.</p><div class="ctas"><a class="btn ink" href="programme.html">Explore the 90-Day Promise</a></div></div>
  {TOOLS3}
</div></section>

<nav class="chapnav" aria-label="Solutions chapters"><a class="ch-vis" href="#visibility">01 Brand visibility</a><a class="ch-ent" href="#enterprise">02 Build an enterprise</a><a class="ch-scale" href="#scale">03 Upgrade to scale</a></nav>

<section class="band ch-vis" id="visibility"><div class="wrap">
  <div class="grid2 center">
    <div>
      <p class="kick">01 · Brand visibility</p>
      <h2>A ship that travels in the night is not seen by anyone.</h2>
      <p class="lead">A strong business can still go unnoticed. Make it easy for the right customers to recognise your brand, trust what you offer and start a conversation.</p>
    </div>
    {SHIP_SCENE}
  </div>
  <ol class="steps3">
    <li><span>01</span><h3>Recognition</h3><p>Be noticed by the right buyers.</p></li>
    <li><span>02</span><h3>Trust</h3><p>Show why buyers can rely on you.</p></li>
    <li><span>03</span><h3>Opportunities</h3><p>Turn interest into qualified enquiries.</p></li>
  </ol>
  <h3 class="flow-h">Marketing 95% (not advertising spend) and 5% sales.</h3>
  {FLOW}
</div></section>

<section class="band sage ch-ent" id="enterprise"><div class="wrap">
  <div class="grid2 center">
    <div>
      <p class="kick">02 · Build an enterprise</p>
      <h2>Building an Enterprise is like Building an Aeroplane while flying.</h2>
      <p class="src" style="margin-top:8px">Paraphrase of an entrepreneurship metaphor used by <a href="https://achievement.org/video/reid-hoffman-21/" rel="noopener">Reid Hoffman</a>.</p>
      <p class="lead">We understand how difficult it is. Build the enterprise while generating revenue and improving profitability. Develop the talent, technology, software, infrastructure and equipment that let you deliver as you grow.</p>
      <ul class="pills" aria-label="Enterprise capabilities"><li>Talent</li><li>Technology</li><li>Software</li><li>Infrastructure</li><li>Equipment</li></ul>
    </div>
    {BUILD_SCENE}
  </div>
</div></section>

<section class="band ch-scale" id="scale"><div class="wrap">
  <div class="grid2 center" style="margin-bottom:40px">
    <div>
      <p class="kick">03 · Upgrade to scale</p>
      <h2>What needs to change for the next stage of growth?</h2>
      <p class="lead">Think of the jump from a small aircraft to Boeing- or Airbus-scale operations. A larger enterprise needs stronger systems at every point, starting with the capabilities of the people running it.</p>
    </div>
    {SCALE_SCENE}
  </div>
  <div class="plane">
    <div class="fig" role="img" aria-label="Aircraft diagram with numbered callouts: cockpit, engines, wings, landing gear"><svg id="plane"></svg></div>
    <ul class="parts">
      <li><span>1</span><b>Cockpit</b><span>Leadership and decision-making</span></li>
      <li><span>2</span><b>Engines</b><span>Technology and equipment</span></li>
      <li><span>3</span><b>Wings</b><span>Talent and capacity</span></li>
      <li><span>4</span><b>Landing gear</b><span>Infrastructure and operating software</span></li>
    </ul>
  </div>
  <ol class="steps3" style="margin-top:40px">
    <li><span>01</span><h3>Map existing talent</h3><p>Use ABC talent segmentation.</p></li>
    <li><span>02</span><h3>Identify skill gaps</h3><p>Compare current ability with what growth demands.</p></li>
    <li><span>03</span><h3>Train for the next stage</h3><p>Build the missing capabilities before they slow growth.</p></li>
  </ol>
</div></section>
""" + CTA)

PAGES["programme.html"] = ("90-Day Promise: what changes between Day 1 and Day 90",
 "FOICT's 90-Day Promise: assess, prioritise, implement and review, with an ABC Talent Map, Skills Action Plan and 360° Balanced Scorecard.",
 phero("90-Day Promise", "What changes between Day 1 and Day 90?", "Three working tools, clear ownership and progress tracked against the starting baseline.",
       [("90", "days, four phases"), ("3", "tangible outputs"), ("Weekly", "progress reviews")]) + f"""
<section class="band"><div class="wrap">
  <div class="sec-head"><h2>Explore the programme</h2><p class="lead">Drag the timeline or choose a phase.</p></div>
  {PHASEX}
</div></section>

<section class="band sage"><div class="wrap">
  <h2 style="margin-bottom:28px">Three tangible outputs</h2>
  <div class="grid3">
    <div class="card"><h3>ABC Talent Map</h3><p>A team-wide capability map with role decisions.</p></div>
    <div class="card"><h3>Skills Action Plan</h3><p>Priority skill gaps paired with named owners.</p></div>
    <div class="card"><h3>360° Balanced Scorecard</h3><p>Weekly KPIs tracked against the Day 1 baseline.</p></div>
  </div>
</div></section>

{PROMISE}

<section class="band"><div class="wrap grid2">
  <div><h2>Scope and responsibilities</h2>
    <ul class="fit"><li><span>FOICT helps develop people and improve how teams work. The client is directly responsible for sales and production.</span></li><li><span>At the start, FOICT and the client agree on what to measure and who is responsible. They review progress each week.</span></li></ul></div>
  <div class="card"><h3>15-day refund policy</h3><p>If you're not satisfied within the first 15 days, you can request a full refund under the agreed engagement terms. Review the eligibility and request process before signing.</p><p style="margin-top:12px"><a href="refund-policy.html">Read the refund policy</a></p></div>
</div></section>

<section class="band sage"><div class="wrap grid2">
  <div><h3>A good fit if you</h3><ul class="fit"><li><span>Run an SME at ₹10 crore+ annual turnover</span></li><li><span>Want to build a ₹100 crore business</span></li><li><span>Are committed to succeed, and will give your managers' time every week</span></li><li><span>Are willing to make role decisions based on the data</span></li></ul></div>
  <div><h3>Not a fit if you</h3><ul class="fit no"><li><span>Want someone to run sales or production for you</span></li><li><span>Are looking for a one-off training session</span></li><li><span>Can't share real numbers for the baseline</span></li><li><span>Are below ₹10 crore turnover today</span></li></ul></div>
</div></section>
""" + CTA)

# ---------------- ABOUT ----------------
PAGES["about.html"] = ("About FOICT",
 "About FOICT, Finding Opportunities in Changing Times: how the SME growth consultancy works with owner-led Indian businesses of ₹10 crore+ turnover.",
 phero("About", "Finding opportunities in changing times", "We work with a handful of owner-led businesses at a time. That's deliberate: when our fee depends on your results, we can't spread ourselves thin.") + ABOUT_BODY + CTA)

# ---------------- ELIGIBILITY ----------------
PAGES["eligibility.html"] = ("Check eligibility",
 "Check if your business qualifies for FOICT's 90-Day Programme. ₹10 crore+ turnover, ₹499 refundable assessment, 30-minute discovery call.",
 """<section class="band dark"><div class="wrap formwrap">
  <div>
    <p class="crumbs"><a href="index.html">Home</a> / Check eligibility</p>
    <h1 style="font-size:clamp(36px,4.6vw,56px)">Want to build a <span class="accent">₹100 crore</span> business?</h1>
    <p class="lead">Check the turnover requirement and prepare a business assessment for a 30-minute discovery call. Minimum business size: ₹10 crore in annual turnover.</p>
    <ol class="steps"><li>Confirm your turnover band</li><li>Send your business assessment</li><li>Pay the ₹499 assessment fee</li><li>Book a 30-minute discovery call</li></ol>
    <p class="fee"><b>₹499</b> assessment fee. If FOICT does not accept your application, the full ₹499 is refunded.</p>
  </div>
  <form class="fcard" id="form" novalidate>
    <fieldset id="turnover">
      <legend>Annual turnover</legend>
      <div class="opts">
        <label class="opt"><input type="radio" name="turnover" value="Below ₹10 crore"> Below ₹10 crore</label>
        <label class="opt"><input type="radio" name="turnover" value="₹10 crore to below ₹25 crore"> ₹10 crore to below ₹25 crore</label>
        <label class="opt"><input type="radio" name="turnover" value="₹25 crore and above"> ₹25 crore and above</label>
      </div>
      <div class="err" id="e-turnover"></div>
    </fieldset>
    <div class="fgrid">
      <div class="f"><label for="name">Your name</label><input type="text" id="name" maxlength="80" autocomplete="name"><div class="err" id="e-name"></div></div>
      <div class="f"><label for="role">Your role</label><input type="text" id="role" maxlength="60" placeholder="Founder, MD, Director" autocomplete="organization-title"><div class="err" id="e-role"></div></div>
      <div class="f"><label for="biz">Business name</label><input type="text" id="biz" maxlength="120" autocomplete="organization"><div class="err" id="e-biz"></div></div>
      <div class="f"><label for="ind">Industry</label><input type="text" id="ind" maxlength="80"><div class="err" id="e-ind"></div></div>
      <div class="f"><label for="phone">Mobile (WhatsApp)</label><input type="tel" id="phone" maxlength="18" inputmode="tel" autocomplete="tel" placeholder="98xxxxxxxx"><div class="err" id="e-phone"></div></div>
      <div class="f"><label for="email">Email</label><input type="email" id="email" maxlength="120" autocomplete="email"><div class="err" id="e-email"></div></div>
      <div class="f"><label for="city">City</label><input type="text" id="city" maxlength="60" autocomplete="address-level2"><div class="err" id="e-city"></div></div>
      <div class="f"><label for="team">Team size</label><select id="team"><option value="">Select</option><option>Under 25</option><option>25–100</option><option>100–300</option><option>300+</option></select><div class="err" id="e-team"></div></div>
    </div>
    <div class="f"><label for="chal">What growth or profit challenge should we review?</label><textarea id="chal" maxlength="1200"></textarea><div class="err" id="e-chal"></div></div>
    <input class="hp" type="text" id="website" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
    <label class="consent"><input type="checkbox" id="consent"><span>I agree that FOICT may contact me about this application, as set out in the <a href="privacy.html">privacy policy</a>.</span></label>
    <div class="err" id="e-consent"></div>
    <button class="btn ink" type="submit" style="width:100%;margin-top:6px">Send my assessment</button>
    <p class="note">No payment is taken on this page. You'll get the payment and booking links after we receive your assessment.</p>
    <div id="msg" role="status" aria-live="polite" tabindex="-1"></div>
  </form>
</div></section>
""")

# ---------------- FAQ ----------------
FAQS = [
 ("The guarantee", [
  ("What exactly do you guarantee?", "On Day 1 we agree the outcomes to measure and record your baseline. Our fee is tied to those agreed outcomes, and the full terms are in the engagement agreement you sign before we start."),
  ("Why do you choose clients so strictly?", "A results-backed engagement only works when the owner and managers commit time every week. We'd rather decline than take on an engagement that can't succeed."),
  ("What if it isn't working?", "You can request a full refund within the first 15 days under the engagement terms. After that, the weekly scorecard shows both of us exactly where things stand.")]),
 ("Fit and fees", [
  ("Why only ₹10 crore+ businesses?", "At that size the people and systems problems we solve have the biggest effect on profit, and the team is large enough for talent mapping and a scorecard to change results within 90 days."),
  ("What is the ₹499 fee for?", "It covers our review of your assessment before the discovery call. If we don't accept your application, the full ₹499 is refunded."),
  ("What does the full programme cost?", "Pricing depends on team size and scope, and is confirmed in writing after the discovery call, before you commit to anything.")]),
 ("How it works", [
  ("Will you run my sales team?", "No. You stay responsible for sales and production. We build the people, skills and measurement that make your sales and operations perform."),
  ("How much of my team's time does it take?", "Expect a weekly scorecard review with your managers plus training sessions in Phase 3. Exact time is agreed at scope sign-off."),
  ("Do you work outside my city?", "Yes. Reviews can run online, with on-site sessions where they add value."),
  ("When will I see results?", "You see your own baseline in the first week and your scorecard moving every week after that. The Day 90 review compares every agreed number with Day 1, so you judge the result on facts, not on our word."),
  ("What happens after Day 90?", "You keep all three tools and a plan for the next 90 days. Whether we carry on working together is entirely your decision.")]),
]
SLUG = {"The guarantee": "guarantee", "Fit and fees": "fees", "How it works": "process"}
qa = ""
for sec, items in FAQS:
    qa += f'<h2 class="fq" id="{SLUG[sec]}">{sec}</h2>' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items)
FAQ_LD = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for _, its in FAQS for q, a in its]}
PAGES["faq.html"] = ("FAQ: results-backed growth consulting",
 "Answers about FOICT's results guarantee, eligibility, the ₹499 assessment fee, refunds and how the 90-Day Programme runs.",
 phero("FAQ", "Questions we get on almost every call", "If yours isn't here, ask it on the discovery call. We'd rather you ask than guess.") +
 f'<section class="band"><div class="wrap faq"><nav class="faqnav" aria-label="FAQ sections">' + "".join(f'<a href="#{SLUG[s]}">{s}</a>' for s, _ in FAQS) + f'</nav><div>{qa}</div></div></section><script type="application/ld+json">{json.dumps(FAQ_LD, ensure_ascii=False)}</script>' + CTA)

# ---------------- CONTACT ----------------
PAGES["contact.html"] = ("Contact FOICT",
 "Contact FOICT, the SME growth consultancy. Start with the two-minute eligibility check for businesses at ₹10 crore+ turnover, then book a 30-minute discovery call.",
 phero("Contact", "Talk to FOICT", "The fastest route is the eligibility check: it gets your details to us and books a discovery call. We reply within one working day.") + """
<section class="band"><div class="wrap">
  <h2>How it works</h2>
  <ol class="steps3">
    <li><span>01</span><h3>Send your assessment</h3><p>Confirm your turnover band and tell us the challenge. It takes about two minutes.</p></li>
    <li><span>02</span><h3>Pay the ₹499 fee</h3><p>Refunded in full if FOICT does not accept your application.</p></li>
    <li><span>03</span><h3>Book a discovery call</h3><p>30 minutes on your business, your numbers and whether we're a fit.</p></li>
  </ol>
  <div class="ctas"><a class="btn ink" href="eligibility.html">Check eligibility</a><a class="btn line" href="diagnostic.html">Try the free growth check</a></div>
</div></section>
<section class="band sage"><div class="wrap">
  <h2 style="margin-bottom:28px">""" + ("Contact details" if len(CONTACTS) > 1 else "When we are available") + """</h2>
  <div class="grid3">""" + CARDS + """</div>
</div></section>
""")

# ---------------- LEGAL ----------------
DRAFT = "" if C["legal_reviewed"] else '<p class="draft"><b>Draft.</b> This policy is awaiting legal review and is not yet in force.</p>'
LEGAL = {
 "privacy.html": ("Privacy policy", "How FOICT collects, uses and protects information submitted through this website.", """
<p class="upd">Last updated: {d}</p>
<h2>Who we are</h2><p>This website is operated by {who}. For privacy questions, contact us at the email on our <a href="contact.html">contact page</a>.</p>
<h2>What we collect</h2><p>When you submit the eligibility form we collect your name, role, business name, industry, city, team size, turnover band, mobile number, email address and the challenge you describe. We do not collect payment details on this website.</p>
<h2>Why we use it</h2><ul><li>To assess your application and contact you about it</li><li>To arrange a discovery call</li><li>To send information relevant to your enquiry</li></ul><p>We process this information on the basis of the consent you give when you submit the form, in line with India's Digital Personal Data Protection Act, 2023.</p>
<h2>Who we share it with</h2><p>We do not sell your data. It is stored in tools we use to run the business (for example Google Workspace) and shared only with people at FOICT who need it to respond to you.</p>
<h2>How long we keep it</h2><p>We keep enquiry data for up to 24 months after our last contact, unless you become a client, in which case contract records are kept as the law requires.</p>
<h2>Your rights</h2><p>You can ask to see, correct or delete your data, or withdraw consent, by emailing us. We will respond within 30 days.</p>
<h2>Cookies</h2><p>This website uses no tracking cookies. Fonts are served from this website, not from a third party. Answers to the growth check are saved only in your own browser.</p>"""),
 "terms.html": ("Terms of use", "Terms for using the FOICT website, including how applications and the results guarantee work.", """
<p class="upd">Last updated: {d}</p>
<h2>Use of this website</h2><p>The content on this website is general information about FOICT's services. It is not professional advice for your specific situation.</p>
<h2>Results and guarantee</h2><p>Any guarantee applies only under the written engagement agreement signed between FOICT and the client, which sets out the agreed outcomes, how they are measured and the remedy if they are not met. Nothing on this website creates a guarantee by itself.</p>
<h2>Applications</h2><p>Submitting the eligibility form does not create a contract. FOICT may accept or decline any application.</p>
<h2>Intellectual property</h2><p>Text, graphics and frameworks on this website belong to FOICT and may not be copied for commercial use without permission.</p>
<h2>Governing law</h2><p>These terms are governed by the laws of India. {courts}</p>"""),
 "refund-policy.html": ("Refund policy", "FOICT's refund policy for the ₹499 assessment fee and the 90-Day Programme.", """
<p class="upd">Last updated: {d}</p>
<h2>₹499 assessment fee</h2><p>If FOICT does not accept your application after reviewing your assessment, the full ₹499 is refunded to the original payment method{days}.</p>
<h2>90-Day Programme: first 15 days</h2><p>If you are not satisfied within the first 15 days of the programme, you can request a full refund of the programme fee by writing to us, under the conditions set out in your signed engagement agreement.</p>
<h2>After 15 days</h2><p>After the first 15 days, refunds and any results-related remedy are governed only by the signed engagement agreement.</p>
<h2>How to request a refund</h2><p>Email us from the address you registered with, giving your business name and payment reference. We confirm receipt within two working days.</p>"""),
}
LV = {"d": TODAY, "who": e(C["legal_name"] or "FOICT") + (", " + e(C["address"]) if C["address"] else ""),
      "courts": f'Courts at {e(C["jurisdiction_city"])} have jurisdiction.' if C["jurisdiction_city"] else "",
      "days": f' within {e(C["refund_days"])} working days' if C["refund_days"] else ""}
for f, (t, desc, body) in LEGAL.items():
    PAGES[f] = (t, desc, phero(t, t, desc) + f'<section class="band"><div class="legal">{DRAFT}{body.format(**LV)}</div></section>')

PAGES["404.html"] = ("Page not found", "This page doesn't exist.",
 '<section class="band nf"><div><b>404</b><h1 style="font-size:36px">We could not find that page</h1><div class="ctas" style="justify-content:center"><a class="btn ink" href="index.html">Go home</a><a class="btn line" href="eligibility.html">Check eligibility</a></div></div></section>')


PAGES["diagnostic.html"] = ("Growth readiness check",
 "Free 2-minute growth readiness check for ₹10 crore+ businesses. Score your people, skills, measurement, visibility and systems, and see where to start.",
 phero("Growth check", "How ready is your business to scale?", "Be honest: 1 means not true at all, 5 means completely true. Your score updates as you go, and nothing leaves your browser.") + """
<section class="band"><div class="wrap diag">
  <div><p class="src" style="margin:0 0 6px">Starting values are set to 3. Adjust each one to match your business.</p><div id="diag"></div></div>
  <aside class="result" aria-live="polite">
    <p class="kick" style="margin:0">Growth readiness</p>
    <div class="score" id="dScore">0<small> / 100</small></div>
    <p class="band-t" id="dBand"></p>
    <p id="dText"></p>
    <div class="bars" id="dBars"></div>
    <p id="dTrack" style="color:#fff;font-weight:600"></p>
    <label for="dTurn" style="margin-top:18px;color:#d9d5f0">Your annual turnover</label>
    <select id="dTurn"><option value="">Select</option><option>Below ₹10 crore</option><option>₹10 crore to below ₹25 crore</option><option>₹25 crore and above</option></select>
    <a class="btn pri" id="dGo" href="eligibility.html" style="margin-top:14px">Check eligibility</a>
    <button class="btn ghost" id="dReset" type="button" style="width:100%;margin-top:10px">Reset answers</button>
  </aside>
</div></section>
""" + CTA)

SERVICE_LD = {"@context": "https://schema.org", "@type": "Service", "name": "FOICT 90-Day Programme", "provider": {"@type": "ProfessionalService", "name": "FOICT"},
  "areaServed": "IN", "serviceType": "Business growth consulting",
  "description": "90-day programme: ABC talent segmentation, skill gap analysis and training, and a 360° balanced scorecard tracked weekly against a Day 1 baseline.",
  "offers": {"@type": "Offer", "name": "Business assessment", "price": "499", "priceCurrency": "INR", "description": "Refunded in full if the application is not accepted."}}
p0 = PAGES["programme.html"]
PAGES["programme.html"] = (p0[0], p0[1], p0[2] + '<script type="application/ld+json">' + json.dumps(SERVICE_LD, ensure_ascii=False) + "</script>")

# ---------------- write ----------------
for f, (title, desc, body) in PAGES.items():
    page = head(f, title, desc) + header(f) + body + FOOT
    if f == "index.html":  # the AmpexWeb credit passes ranking value from the homepage only
        page = page.replace('rel="noopener nofollow">AmpexWeb', 'rel="noopener">AmpexWeb')
    page = page.replace('href="index.html"', 'href="/"')
    page = re.sub(r'href="([a-z-]+)\.html([#?"])', r'href="/\1\2', page)  # clean URLs, no redirect hop
    assert 'class="pend"' not in page, f
    (OUT / f).write_text(page, encoding="utf-8")

v = json.loads((OUT / "vercel.json").read_text())
glob = next(h["headers"] for h in v["headers"] if h["source"] == "/(.*)")
glob[:] = [h for h in glob if h["key"] != "X-Robots-Tag"] + ([] if C["launch"] else [{"key": "X-Robots-Tag", "value": "noindex, nofollow"}])
(OUT / "vercel.json").write_text(json.dumps(v, indent=2) + "\n")

(OUT / "assets" / "logo.svg").write_text(LOGO.replace(' aria-hidden="true"', ' xmlns="http://www.w3.org/2000/svg"'), encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
urls = "".join(f"<url><loc>{DOMAIN}/{'' if f == 'index.html' else f.removesuffix('.html')}</loc><lastmod>{TODAY}</lastmod></url>" for f in PAGES if f != "404.html")
(OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
(OUT / "manifest.webmanifest").write_text(json.dumps({"name": "FOICT", "short_name": "FOICT", "start_url": "/", "display": "standalone", "background_color": "#16132e", "theme_color": "#16132e", "icons": [{"src": "/assets/favicon-192.png", "sizes": "192x192", "type": "image/png"}]}, indent=1))
llms = ["# FOICT", "", "> FOICT (Finding Opportunities in Changing Times) is a growth consultancy for owner-led Indian businesses with ₹10 crore or more in annual turnover. It runs a 90-day, results-measured programme built on three tools: ABC talent segmentation, skill gap analysis and training, and a 360° balanced scorecard tracked weekly against a Day 1 baseline.", "",
        "Key facts:", "- Minimum client size: ₹10 crore annual turnover", "- Assessment fee: ₹499, refunded in full if the application is not accepted", "- Programme refund: full refund if not satisfied within the first 15 days, under the signed engagement terms", "- The client remains responsible for sales and production", "", "## Pages"]
llms += [f"- [{PAGES[f][0]}]({DOMAIN}/{'' if f == 'index.html' else f.removesuffix('.html')}): {PAGES[f][1]}" for f in PAGES if f != "404.html"]
(OUT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")
print("built", len(PAGES), "pages")
if MISSING:
    print("Still needed from FOICT before launch:", ", ".join(MISSING + ([] if HAS_FOUNDER else ["founder"]) + ([] if C["cases"] else ["cases"])))
