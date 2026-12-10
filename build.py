"""Builds the FOICT static site into ./site. Edit DOMAIN, then run: python3 build.py"""
import json, pathlib, datetime

DOMAIN = "https://www.foict.in"  # TODO: confirm FOICT's real domain before launch
OUT = pathlib.Path(__file__).parent  # site lives at repo root
TODAY = datetime.date.today().isoformat()
VER = datetime.datetime.now().strftime("%Y%m%d%H%M")  # cache-buster for CSS/JS

NAV = [("solutions.html", "Solutions"), ("programme.html", "90-Day Programme"), ("diagnostic.html", "Growth check"), ("about.html", "About"), ("faq.html", "FAQ"), ("contact.html", "Contact")]

LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="9" fill="#c6e35b"/><path d="M8 29 L18 19 L23 24 L32 11" fill="none" stroke="#0b2b25" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><path d="M26 11h6v6" fill="none" stroke="#0b2b25" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>'

ORG = {
    "@context": "https://schema.org", "@type": "ProfessionalService", "name": "FOICT",
    "alternateName": "Finding Opportunities in Changing Times",
    "description": "Growth consultancy for owner-led Indian businesses with ₹10 crore+ turnover: ABC talent segmentation, skill gap training and a 360° balanced scorecard in a 90-day programme.",
    "url": DOMAIN + "/", "areaServed": "IN", "logo": DOMAIN + "/assets/logo.svg",
}


def crumb_ld(file, title):
    if file in ("index.html", "404.html"):
        return ""
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": title, "item": DOMAIN + "/" + file}]}
    return '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"


def head(file, title, desc):
    url = DOMAIN + "/" + ("" if file == "index.html" else file)
    full = title if file == "index.html" else f"{title} | FOICT"
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">{'<base href="/">' if file == "404.html" else ""}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="claude:search" content="FOICT growth consultancy website page: {title}. A multi-page site for a consultancy serving ₹10 crore+ Indian businesses, in deep green and lime with serif headlines.">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="FOICT"><meta property="og:title" content="{full}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b2b25">
<link rel="icon" href="assets/logo.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.webmanifest">
<script type="speculationrules">{{"prerender":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
<link rel="preload" href="assets/fonts/source-serif-4-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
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
    <a class="logo" href="index.html">{LOGO}<span>Foict<small>The SME growth consultancy</small></span></a>
    <button class="menu" id="menuBtn" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">{links}<a class="btn pri" href="eligibility.html"{" aria-current=\"page\"" if file == "eligibility.html" else ""}>Check eligibility</a></nav>
  </div>
</header>
<div class="strip">We charge for results, not hours. Outcomes are agreed and measured from Day 1. <a href="programme.html#guarantee">How it works</a></div>
<main id="main">
"""


CTA = """<section class="cta band tight"><div class="wrap"><div><h2>Think your business is ready for the next stage?</h2><p>The eligibility check takes about two minutes. If it looks like a fit, we'll call to set up a 30-minute conversation.</p></div><a class="btn ink" href="eligibility.html">Check eligibility</a></div></section>
"""

FOOT = f"""</main>
<footer class="foot">
  <div class="cols">
    <div class="about">
      <a class="logo" href="index.html">{LOGO}<span>Foict</span></a>
      <p>Finding Opportunities in Changing Times. We create the power of unfair advantage in business for owner-led companies across India.</p>
    </div>
    <div><p class="fh">Explore</p><ul><li><a href="solutions.html">Solutions</a></li><li><a href="programme.html">90-Day Programme</a></li><li><a href="about.html">About and results</a></li><li><a href="faq.html">FAQ</a></li><li><a href="eligibility.html">Check eligibility</a></li></ul></div>
    <div><p class="fh">Contact</p><ul id="contactList"></ul></div>
    <div><p class="fh">Legal</p><ul><li><a href="privacy.html">Privacy policy</a></li><li><a href="terms.html">Terms of use</a></li><li><a href="refund-policy.html">Refund policy</a></li></ul></div>
  </div>
  <div class="base"><span>© <span data-year></span> FOICT. All rights reserved.</span><span>Website by <a href="https://ampexweb.com" rel="noopener">AmpexWeb</a></span></div>
</footer>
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
    "ship": '<svg class="ico" viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="12" fill="#0b2b25"/><path d="M10 36h36l-6 8H16z" fill="#c6e35b"/><path d="M28 12v22M28 14l10 16H28" fill="none" stroke="#fff" stroke-width="2.5"/><circle cx="44" cy="14" r="3" fill="#ff7a5c"/></svg>',
    "plane": '<svg class="ico" viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="12" fill="#0b2b25"/><path d="M8 30l22-6 16-12 2 4-12 14-6 14-4-2 2-10-16 2z" fill="#c6e35b"/><path d="M14 40h10M30 44h12" stroke="#fff" stroke-width="2.5" stroke-dasharray="3 3"/></svg>',
    "bars": '<svg class="ico" viewBox="0 0 56 56" aria-hidden="true"><rect width="56" height="56" rx="12" fill="#0b2b25"/><path d="M12 40h10V30H12zM24 40h10V22H24zM36 40h10V12H36z" fill="#c6e35b"/><path d="M10 44h36" stroke="#fff" stroke-width="2.5"/></svg>',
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
<defs><linearGradient id="sky1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#061a16"/><stop offset="1" stop-color="#12392f"/></linearGradient>
<linearGradient id="beam1" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#c6e35b" stop-opacity=".75"/><stop offset="1" stop-color="#c6e35b" stop-opacity="0"/></linearGradient>
<linearGradient id="sea1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d3029"/><stop offset="1" stop-color="#061a16"/></linearGradient></defs>
<rect width="600" height="360" fill="url(#sky1)"/>{STARS}
<circle cx="88" cy="70" r="20" fill="#e9f2c8"/><circle cx="97" cy="64" r="18" fill="#0a221d"/>
<path class="beam" d="M500 118 L-40 40 L-40 230 Z" fill="url(#beam1)" opacity=".55"/>
<path d="M430 360 L470 236 Q500 214 560 222 L600 240 L600 360Z" fill="#081f1a"/>
<path d="M490 230 L496 128 L512 128 L518 230Z" fill="#fbfaf5"/><path d="M493 190h22v10h-22zM494 156h20v9h-20z" fill="#ff7a5c"/>
<rect x="492" y="108" width="24" height="20" rx="3" fill="#0b2b25" stroke="#c6e35b" stroke-width="2"/><circle cx="504" cy="118" r="6" fill="#c6e35b"/><path d="M488 108h32l-16-12z" fill="#fbfaf5"/>
<rect y="262" width="600" height="98" fill="url(#sea1)"/>
<g class="bob"><g transform="translate(150 214)">
<path d="M0 30 L170 30 L150 58 L18 58 Z" fill="#fbfaf5"/><path d="M0 30 L170 30 L166 36 L3 36Z" fill="#c6e35b"/>
<rect x="44" y="6" width="74" height="24" rx="3" fill="#dfe9e4"/><rect x="62" y="-10" width="40" height="16" rx="2" fill="#dfe9e4"/>
<path d="M81 -10 V-46 M81 -40 L112 -22" stroke="#dfe9e4" stroke-width="3" fill="none"/>
<g class="glow">{"".join(f'<rect x="{52+i*16}" y="13" width="9" height="8" rx="1.5" fill="#ffd66b"/>' for i in range(4))}</g>
<path d="M0 58 Q85 66 170 58" stroke="#c6e35b" stroke-width="2" fill="none" opacity=".3"/></g></g>
<g class="waves"><path d="M0 0 {WAVE}" transform="translate(0 270)" fill="none" stroke="#7d9b8f" stroke-width="2" opacity=".5"/></g>
<g class="waves b"><path d="M0 0 {WAVE}" transform="translate(-60 300)" fill="none" stroke="#7d9b8f" stroke-width="2" opacity=".35"/></g>
<g class="waves"><path d="M0 0 {WAVE}" transform="translate(-30 332)" fill="none" stroke="#7d9b8f" stroke-width="2" opacity=".25"/></g>
</svg><span class="cap" aria-hidden="true">Visibility turns the light on</span></div>"""

def _part(dx, dy, delay, body):
    return f'<g class="part" style="--dx:{dx}px;--dy:{dy}px;animation-delay:{delay}s">{body}</g>'

BUILD_SCENE = f"""<div class="scene" role="img" aria-label="Animated scene: an aeroplane in flight while its wings, engines, tail and landing gear are fitted piece by piece">
<svg viewBox="0 0 600 360" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="sky2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#12392f"/><stop offset="1" stop-color="#1b4a3e"/></linearGradient></defs>
<rect width="600" height="360" fill="url(#sky2)"/>
<g class="cloud" opacity=".22"><ellipse cx="0" cy="70" rx="70" ry="16" fill="#fff"/><ellipse cx="30" cy="60" rx="40" ry="14" fill="#fff"/></g>
<g class="cloud b" opacity=".16"><ellipse cx="0" cy="290" rx="90" ry="18" fill="#fff"/></g>
<g class="cloud" style="animation-delay:-8s" opacity=".14"><ellipse cx="0" cy="200" rx="60" ry="12" fill="#fff"/></g>
<g class="bob"><g transform="translate(300 180)">
<path d="M-170 0 Q-180 -18 -150 -20 L150 -16 Q190 -12 196 0 Q190 12 150 16 L-150 20 Q-180 18 -170 0Z" fill="#fbfaf5"/>
{"".join(f'<circle cx="{-110+i*26}" cy="-2" r="3.5" fill="#7d9b8f"/>' for i in range(9))}
<path d="M168 -7 Q184 -6 188 0 L168 0Z" fill="#0b2b25"/>
{_part(-120,-140,0,'<path d="M-20 -16 L-90 -120 L-58 -120 L50 -16Z" fill="#dfe9e4"/><circle class="spark" cx="10" cy="-16" r="6" fill="#c6e35b"/>')}
{_part(-120,140,.6,'<path d="M-20 16 L-90 120 L-58 120 L50 16Z" fill="#dfe9e4"/><circle class="spark" cx="10" cy="16" r="6" fill="#c6e35b"/>')}
{_part(160,-120,1.2,'<rect x="-62" y="-84" width="44" height="16" rx="8" fill="#c6e35b"/><circle class="spark" cx="-40" cy="-76" r="6" fill="#fff"/>')}
{_part(160,120,1.8,'<rect x="-62" y="68" width="44" height="16" rx="8" fill="#c6e35b"/><circle class="spark" cx="-40" cy="76" r="6" fill="#fff"/>')}
{_part(-200,-40,2.4,'<path d="M-150 -16 L-188 -64 L-166 -64 L-124 -16Z" fill="#dfe9e4"/>')}
{_part(0,140,3,'<path d="M30 20 v18 M24 40 h12 M-80 20 v18 M-86 40 h12" stroke="#ff7a5c" stroke-width="4" stroke-linecap="round"/>')}
</g></g>
<g opacity=".5">{"".join(f'<line class="trailm" x1="{40-i*6}" x2="{120-i*6}" y1="{172+i*8}" y2="{172+i*8}" stroke="#c6e35b" stroke-width="2"/>' for i in range(3))}</g>
</svg><span class="cap" aria-hidden="true">Fitting parts without landing</span></div>"""

SCALE_SCENE = f"""<div class="scene" role="img" aria-label="Animated scene: a small aircraft growing into a large airliner">
<svg viewBox="0 0 600 360" preserveAspectRatio="xMidYMid meet">
<rect width="600" height="360" fill="#0b2b25"/>
{"".join(f'<line x1="0" x2="600" y1="{y}" y2="{y}" stroke="#ffffff0d"/>' for y in range(40,360,40))}
<g class="cloud b" opacity=".14"><ellipse cx="0" cy="80" rx="80" ry="16" fill="#fff"/></g>
<g class="grow"><g transform="translate(300 190)">
<path d="M-200 0 Q-212 -22 -176 -24 L180 -20 Q230 -14 236 0 Q230 14 180 20 L-176 24 Q-212 22 -200 0Z" fill="#fbfaf5"/>
<path d="M-30 -20 L-110 -140 L-70 -140 L60 -20Z M-30 20 L-110 140 L-70 140 L60 20Z" fill="#dfe9e4"/>
<path d="M-176 -20 L-218 -74 L-192 -74 L-146 -20Z" fill="#dfe9e4"/>
<rect x="-74" y="-100" width="46" height="18" rx="9" fill="#c6e35b"/><rect x="-74" y="82" width="46" height="18" rx="9" fill="#c6e35b"/>
{"".join(f'<circle cx="{-140+i*30}" cy="-2" r="4" fill="#7d9b8f"/>' for i in range(10))}
<path d="M196 -8 Q218 -6 222 0 L196 0Z" fill="#0b2b25"/></g></g>
</svg><span class="cap" aria-hidden="true">Small aircraft to airliner</span></div>"""

PAGES = {}

# ---------------- HOME ----------------
PAGES["index.html"] = ("FOICT | Growth consultancy for ₹10 crore+ businesses",
 "Growth consultancy for ₹10 crore+ owner-led businesses. A 90-day, results-backed programme: talent mapping, skills training and a weekly scorecard.",
 f"""<section class="hero band"><div class="wrap">
  <div>
    <h1>We create the power of <span class="accent">unfair advantage</span> in business</h1>
    <p class="lead">You built a ₹10 crore company on your own judgement. Getting to ₹100 crore takes a team that can make those calls without you. That's the part we fix, in 90 days, with numbers you can check every week.</p>
    <div class="ctas"><a class="btn pri" href="eligibility.html">Check eligibility</a><a class="btn ghost" href="diagnostic.html">Take the free growth check</a></div>
    <p class="facts"><span><b>₹10 crore+</b> turnover</span><span><b data-n="90" data-s=" days">90 days</b> to measurable change</span><span><b data-n="150" data-s="+">150+</b> business frameworks</span></p>
  </div>
  <div class="climb" role="img" aria-label="Flight plan from a Day 1 baseline through Assess, Prioritise and Implement to a Day 90 review"><svg id="climb"></svg></div>
</div></section>

<section class="band"><div class="wrap symp">
  <h2>Sound familiar?</h2>
  <ul class="symptoms">
    <li>You still sign off every purchase above ₹25,000.</li>
    <li>Revenue went up last year. Profit didn't.</li>
    <li>You hired a manager to free up your time, and now you manage the manager.</li>
    <li>A two-week holiday means the phone rings every hour.</li>
    <li>Your best salesperson left, and two clients went with them.</li>
    <li>Everyone is busy, but nobody can tell you this week's numbers.</li>
  </ul>
  <p class="aside">None of this is a sales or marketing problem. It's a people and systems problem, and it's very common at this size.</p>
</div></section>

<section class="band sage"><div class="wrap grid2 center">
  <div>
    <h2>Only 23 out of every 100 employees in India are engaged at work</h2>
    <p class="lead">The rest turn up, do what's asked and go home. At ₹5 crore you can carry that yourself. At ₹50 crore it quietly caps you.</p>
    <div class="key">
      <div><b style="color:#4a6e0a" data-n="23" data-s="%">23%</b><span>Engaged: they own their results and improve the work</span></div>
      <div><b style="color:#4d6a5e" data-n="59" data-s="%">59%</b><span>Not engaged: present, doing the minimum</span></div>
      <div><b style="color:#b8401f" data-n="18" data-s="%">18%</b><span>Actively disengaged: working against you</span></div>
    </div>
    {GALLUP}
  </div>
  <div class="dots" id="dots" role="img" aria-label="100 dots: 23 engaged, 59 not engaged, 18 actively disengaged"></div>
</div></section>

<section class="band"><div class="wrap">
  <h2 style="max-width:18em">Where growth usually gets stuck</h2>
  <div class="walls">
    <a href="solutions.html#visibility"><h3>Nobody outside knows how good you are</h3><p>Plenty of strong ₹20 crore businesses are invisible to the buyers they want. That's brand visibility, and it's mostly marketing, not ad spend.</p><span aria-hidden="true">→</span></a>
    <a href="solutions.html#enterprise"><h3>You're building the plane while flying it</h3><p>New people, new software, a second plant, all while this month's orders still have to go out on time.</p><span aria-hidden="true">→</span></a>
    <a href="solutions.html#scale"><h3>What got you here won't get you there</h3><p>The systems that ran a 40-person company start to creak at 150. The upgrade starts with the people at the top.</p><span aria-hidden="true">→</span></a>
  </div>
</div></section>

<section class="band dark"><div class="wrap grid2 center">
  <div><h2>Not sure where you stand?</h2><p class="lead">Eight honest questions, about two minutes. You'll get a score and the one area we'd look at first. Nothing is sent to us unless you choose to apply.</p><div class="ctas"><a class="btn pri" href="diagnostic.html">Take the growth check</a></div></div>
  {SCALE_SCENE}
</div></section>

<section class="band"><div class="wrap grid2 center">
  <div>
    <h2>What gets measured delivers results</h2>
    <p class="lead">Everything we do runs on one simple model. Three working tools, each owned by one of your managers, all checked in a single weekly review against your Day 1 numbers.</p>
    <ul class="mlist">
      <li><b>People.</b> The ABC talent map shows who carries the business, who can grow and who is holding it back.</li>
      <li><b>Skills.</b> A skills action plan closes the specific gaps your next stage needs, each with a named owner.</li>
      <li><b>Measurement.</b> The 360° scorecard gives every outcome one owner and one weekly number.</li>
    </ul>
    <div class="ctas"><a class="btn ink" href="programme.html">See how the 90 days run</a></div>
  </div>
  <div class="model" role="img" aria-label="The FOICT 90-Day Promise: ABC talent map, skills plan and 360 degree scorecard around a weekly review">
<svg viewBox="0 0 400 400">
<circle cx="200" cy="200" r="182" fill="none" stroke="#c6e35b" stroke-width="2" stroke-dasharray="4 10" class="spin"/>
<path d="M200 40 A160 160 0 0 1 338.6 280 L268.3 240 A80 80 0 0 0 200 120Z" fill="#0b2b25"/>
<path d="M338.6 280 A160 160 0 0 1 61.4 280 L131.7 240 A80 80 0 0 0 268.3 240Z" fill="#12392f"/>
<path d="M61.4 280 A160 160 0 0 1 200 40 L200 120 A80 80 0 0 0 131.7 240Z" fill="#1b4a3e"/>
<g stroke="#fbfaf5" stroke-width="4"><line x1="200" y1="40" x2="200" y2="120"/><line x1="338.6" y1="280" x2="268.3" y2="240"/><line x1="61.4" y1="280" x2="131.7" y2="240"/></g>
<circle cx="200" cy="200" r="74" fill="#c6e35b"/>
<text x="200" y="192" text-anchor="middle" font-family="Source Serif 4, Georgia, serif" font-weight="700" font-size="22" fill="#0b2b25">90-Day</text>
<text x="200" y="218" text-anchor="middle" font-family="Source Serif 4, Georgia, serif" font-weight="700" font-size="22" fill="#0b2b25">Promise</text>
<g font-family="Inter, sans-serif" font-weight="700" fill="#fff" text-anchor="middle">
<text x="306" y="134" font-size="17">People</text><text x="306" y="154" font-size="13" font-weight="500" fill="#c6e35b">ABC map</text>
<text x="200" y="322" font-size="17">Measurement</text><text x="200" y="342" font-size="13" font-weight="500" fill="#c6e35b">360° scorecard</text>
<text x="94" y="134" font-size="17">Skills</text><text x="94" y="154" font-size="13" font-weight="500" fill="#c6e35b">Action plan</text>
</g>
</svg></div>
</div></section>

<section class="band sage"><div class="wrap">
  <div class="sec-head"><h2>Not a coach. Not a typical consultant.</h2><p class="lead">Owners usually ask how we're different. This is the honest answer.</p></div>
  <p class="swipe">Swipe the table to compare →</p><div class="scroll"><table class="cmp">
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

<section class="band"><div class="wrap founder-note">
  <div class="ph-img">Founder photo pending</div>
  <div>
    <h2>Why FOICT charges for results</h2>
    <p class="lead">A short note from the founder: why FOICT was set up, the kind of businesses it works with, and why the fee depends on your numbers moving.</p>
    <p style="margin-top:14px"><span class="pend">Awaiting founder's note, name and photo from FOICT</span></p>
    <div class="ctas"><a class="btn line" href="about.html">About FOICT</a></div>
  </div>
</div></section>


<section class="band dark"><div class="wrap">
  <div class="sec-head"><h2>What the 90 days look like</h2><p class="lead">On Day 1 we write down where you are. Every week after that, we check the same numbers together. No surprises on Day 90.</p></div>
  {PHASES.format(a="", b="", c="", d="")}
</div></section>

<section class="band dark"><div class="wrap promise">
  <div class="seal" aria-hidden="true"><svg viewBox="0 0 200 200"><defs><path id="sealc" d="M100 100 m-74 0 a74 74 0 1 1 148 0 a74 74 0 1 1 -148 0"/></defs>
    <circle cx="100" cy="100" r="96" fill="#c6e35b"/><circle cx="100" cy="100" r="86" fill="none" stroke="#0b2b25" stroke-width="2" stroke-dasharray="3 5"/>
    <text font-family="Inter, sans-serif" font-size="11.5" font-weight="700" letter-spacing="1.2" fill="#0b2b25"><textPath href="#sealc">RESULTS-BACKED · AGREED ON DAY 1 · MEASURED WEEKLY · </textPath></text>
    <text x="100" y="96" text-anchor="middle" font-family="Source Serif 4, Georgia, serif" font-weight="700" font-size="34" fill="#0b2b25">90</text>
    <text x="100" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-weight="700" font-size="14" fill="#0b2b25">DAY PROMISE</text></svg></div>
  <div>
    <h2>Our fee is on the line, not just our advice</h2>
    <p class="lead">Growth advisors rarely tie what they charge to what actually changes in your business. We do, and we put it in writing before we start.</p>
    <ol class="pledge">
      <li><span><b>On Day 1</b> we agree which numbers should move, and record where they are today.</span></li>
      <li><span><b>Every week</b> your managers and ours review those same numbers. No moving goalposts.</span></li>
      <li><span><b>In the first 15 days</b>, if it isn't working for you, you get a full refund.</span></li>
    </ol>
    <p style="margin-top:16px"><span class="pend">Exact remedy if agreed outcomes are missed at Day 90: awaiting FOICT's terms</span></p>
    <p class="small">Because we stake our fee, we take on a small number of owners at a time and will tell you on the first call if we don't think we can move your numbers. The ₹499 assessment is refunded in full if we don't accept you.</p>
  </div>
</div></section>
""" + CTA)

# ---------------- SOLUTIONS ----------------
PAGES["solutions.html"] = ("Growth consulting for ₹10–100 crore businesses",
 "Brand visibility, building an enterprise and upgrading to scale: how FOICT solves the three growth walls ₹10–100 crore businesses hit.",
 phero("Solutions", "Where growth gets stuck, and what we do about it", "Most businesses between ₹10 crore and ₹100 crore hit at least one of these. Usually it shows up as a people problem long before it shows up in the P&L.",
       None) + f"""
<section class="band" id="visibility"><div class="wrap grid2">
  <div>
    <p class="kick">Brand visibility</p>
    <h2>A ship that travels at night isn't seen by anyone</h2>
    <p class="lead">A strong business can still go unnoticed. We make it easy for the right customers to recognise your brand, trust what you offer and start a conversation.</p>
    <ul class="fit"><li><span><b>Recognition:</b> be noticed by the right buyers, not every buyer.</span></li><li><span><b>Trust:</b> show clearly why buyers can rely on you.</span></li><li><span><b>Opportunities:</b> turn interest into qualified enquiries.</span></li></ul>
  </div>
  <div style="display:grid;gap:18px">{SHIP_SCENE}<div class="card">
    <h3>Our 95 / 5 rule</h3>
    <p>95% of revenue work is marketing: positioning, reputation, relationships and content. That is not the same as ad spend. Sales closes the last 5%.</p>
    <div class="split" role="img" aria-label="Bar split 95% marketing, 5% sales"><div class="m">95% Marketing</div><div class="s">5%</div></div>
    <div class="splitkey"><p><b>Marketing</b> builds demand so buyers arrive already convinced.</p><p><b>Sales</b> confirms fit and closes, quickly.</p></div>
  </div></div>
</div></section>

<section class="band sage" id="enterprise"><div class="wrap grid2 center">
  <div>
    <p class="kick">Building an enterprise</p>
    <h2>Building an enterprise is like building an aeroplane while flying it</h2>
    <p class="lead">We understand how hard it is. You have to keep revenue and profit climbing while you build the capabilities that let you deliver at a bigger size.</p>
    <ul class="pills" aria-label="Enterprise capabilities"><li>Talent</li><li>Technology</li><li>Software</li><li>Infrastructure</li><li>Equipment</li></ul>
  </div>
  <div style="display:grid;gap:22px">{BUILD_SCENE}<p class="pull">Build the plane without stalling the engines.<small>Paraphrase of an entrepreneurship metaphor popularised by Reid Hoffman.</small></p></div>
</div></section>

<section class="band" id="scale"><div class="wrap">
  <div class="grid2 center" style="margin-bottom:40px"><div><p class="kick">Upgrading to scale</p><h2>What needs to change for the next stage of growth?</h2><p class="lead">Think of the jump from a small aircraft to Airbus-scale operations. A larger enterprise needs stronger systems at every point, starting with the people running it.</p></div>{SCALE_SCENE}</div>
  <div class="plane">
    <div class="fig" role="img" aria-label="Aircraft diagram with four numbered parts: cockpit, wings, engines, landing gear"><svg id="plane"></svg></div>
    <ul class="parts">
      <li><span>1</span><b>Cockpit</b><span>Leadership and decision-making</span></li>
      <li><span>2</span><b>Wings</b><span>Talent and capacity</span></li>
      <li><span>3</span><b>Engines</b><span>Technology and equipment</span></li>
      <li><span>4</span><b>Landing gear</b><span>Infrastructure and operating software</span></li>
    </ul>
  </div>
</div></section>

<section class="band dark"><div class="wrap grid2">
  <div><h2>Same three tools, whichever wall you've hit</h2><p class="lead">We don't sell a different package for each problem. The work starts in the same place every time: your people, their skills, and the numbers they own.</p><div class="ctas"><a class="btn pri" href="programme.html">See the programme</a></div></div>
  {TOOLS.replace('class="tools"', 'class="tools" style="--g:#12392f"')}
</div></section>
""" + CTA)

# ---------------- PROGRAMME ----------------
PAGES["programme.html"] = ("90-Day Programme: talent, skills and scorecard",
 "FOICT's 90-Day Promise: assess, prioritise, implement and review, with an ABC talent map, skills action plan and 360° balanced scorecard tracked weekly.",
 phero("90-Day Programme", "What actually changes between Day 1 and Day 90", "We write down where you are on Day 1. Then every week, your managers and ours look at the same numbers. By Day 90 you can see exactly what moved.",
       [("90", "days, four phases"), ("3", "working tools you keep"), ("Weekly", "progress reviews")]) + f"""
<section class="band"><div class="wrap">
  <h2 style="margin-bottom:36px">How the 90 days run</h2>
  {PHASES.format(a='<ul><li>Role and bottleneck audit</li><li>KPI agreement</li><li>Day 1 baseline report</li></ul>', b='<ul><li>ABC segmentation of every role</li><li>Gaps ranked by profit impact</li><li>Owners named</li></ul>', c='<ul><li>Targeted training</li><li>Role changes</li><li>Weekly scorecard reviews</li></ul>', d='<ul><li>Day 90 vs Day 1 report</li><li>Next-90-day plan</li><li>Handover to your team</li></ul>')}
  <p class="src" style="margin-top:24px">Exact timing of Phases 2 and 3 is agreed at scope sign-off.</p>
</div></section>

<section class="band sage"><div class="wrap">
  <div class="sec-head"><h2>What you're left with</h2><p class="lead">Not a slide deck. Three things your managers open every Monday, long after we've finished.</p></div>
  <div class="grid3">
    <div class="card"><h3>ABC Talent Map</h3><p>A team-wide capability map with a clear decision for every role: grow, keep, change.</p></div>
    <div class="card"><h3>Skills Action Plan</h3><p>Priority skill gaps, each paired with a named owner, a training route and a date.</p></div>
    <div class="card"><h3>360° Balanced Scorecard</h3><p>Weekly KPIs across finance, customers, processes and people, tracked against your Day 1 baseline.</p></div>
  </div>
</div></section>

<section class="band" id="guarantee"><div class="wrap grid2">
  <div>
    <h2>How the guarantee works</h2>
    <p class="lead">Most consultants bill by the day. We don't. On Day 1 we agree which numbers should move, write down where they are today, and our fee depends on them.</p>
    <p style="margin-top:18px"><span class="pend">Exact remedy if agreed outcomes are missed: awaiting FOICT's terms</span></p>
    <p class="lead">It's also why we turn people down. If the owner isn't going to show up every week, no guarantee in the world will help.</p>
  </div>
  <div class="grid2" style="gap:18px">
    <div class="dcard"><h3>FOICT owns</h3><p>Developing your people, improving how teams work, running the tools and the weekly review.</p></div>
    <div class="dcard"><h3>You own</h3><p>Sales and production, decisions on roles, and making your managers available each week.</p></div>
    <div class="dcard"><h3>₹499 assessment</h3><p>Fully refunded if we don't accept your application.</p></div>
    <div class="dcard"><h3>15-day refund</h3><p>Not satisfied in the first 15 days? Full refund under the signed engagement terms. <a href="refund-policy.html" style="color:#c6e35b">Policy</a></p></div>
  </div>
</div></section>

<section class="band sage"><div class="wrap grid2">
  <div><h3>A good fit if you</h3><ul class="fit"><li><span>Run an owner-led business at ₹10 crore+ annual turnover</span></li><li><span>Want to reach the next stage, often ₹100 crore</span></li><li><span>Will commit managers' time every week for 90 days</span></li><li><span>Are willing to make role decisions based on the data</span></li></ul></div>
  <div><h3>Not a fit if you</h3><ul class="fit no"><li><span>Want someone to run sales or production for you</span></li><li><span>Are looking for a one-off training session</span></li><li><span>Can't share real numbers for the baseline</span></li><li><span>Are below ₹10 crore turnover today</span></li></ul></div>
</div></section>
""" + CTA)

# ---------------- ABOUT ----------------
PAGES["about.html"] = ("About FOICT and client results",
 "About FOICT, Finding Opportunities in Changing Times: who we are, how we work and results from client engagements.",
 phero("About", "Finding opportunities in changing times", "We work with a handful of owner-led businesses at a time. That's deliberate: when our fee depends on your results, we can't spread ourselves thin.") + """
<section class="band"><div class="wrap grid2">
  <div class="founder">
    <div class="ph-img">Founder photo pending</div>
    <div><p class="kick">Founder</p><h2 style="font-size:32px">Founder name</h2><p class="lead" style="font-size:17px">Experience, industries served, and why FOICT exists.</p><p style="margin-top:14px"><span class="pend">Awaiting bio and photo from FOICT</span></p></div>
  </div>
  <div>
    <h3>How we work</h3>
    <ul class="fit"><li><span><b>Measured, not opinion.</b> Every recommendation is tied to a KPI on your scorecard.</span></li><li><span><b>People first.</b> Growth stalls in roles and skills long before it shows in the P&amp;L.</span></li><li><span><b>Owner accountable.</b> You stay in the cockpit. We build the crew and the instruments.</span></li><li><span><b>150+ frameworks.</b> Proven tools chosen for your situation, not one template for everyone.</span></li></ul>
  </div>
</div></section>

<section class="band sage" id="results"><div class="wrap">
  <div class="sec-head"><h2>Results from real engagements</h2><p class="lead">Each case shows the Day 1 baseline, the Day 90 result and the owner's own words.</p></div>
  <div class="grid3">
    <article class="case"><p class="kick">Case study 1</p><h3>Client name, industry, turnover band</h3>
      <dl><dt>Before</dt><dd>Where the business was on Day 1</dd><dt>What changed</dt><dd>The roles, skills and measures we put in</dd><dt>After 90 days</dt><dd>The KPI that moved, with the number</dd><dt>In the owner's words</dt><dd>One honest sentence</dd></dl>
      <p><span class="pend">Pending client data and permission</span></p></article>
    <article class="case"><p class="kick">Case study 2</p><h3>Client name, industry, turnover band</h3>
      <dl><dt>Before</dt><dd>Where the business was on Day 1</dd><dt>What changed</dt><dd>The roles, skills and measures we put in</dd><dt>After 90 days</dt><dd>The KPI that moved, with the number</dd><dt>In the owner's words</dt><dd>One honest sentence</dd></dl>
      <p><span class="pend">Pending client data and permission</span></p></article>
    <article class="case"><p class="kick">Case study 3</p><h3>Client name, industry, turnover band</h3>
      <dl><dt>Before</dt><dd>Where the business was on Day 1</dd><dt>What changed</dt><dd>The roles, skills and measures we put in</dd><dt>After 90 days</dt><dd>The KPI that moved, with the number</dd><dt>In the owner's words</dt><dd>One honest sentence</dd></dl>
      <p><span class="pend">Pending client data and permission</span></p></article>
  </div>
</div></section>
""" + CTA)

# ---------------- ELIGIBILITY ----------------
PAGES["eligibility.html"] = ("Check eligibility",
 "Check if your business qualifies for FOICT's 90-Day Programme. ₹10 crore+ turnover, ₹499 refundable assessment, 30-minute discovery call.",
 """<section class="band dark"><div class="wrap formwrap">
  <div>
    <p class="crumbs"><a href="index.html">Home</a> / Check eligibility</p>
    <h1 style="font-size:clamp(36px,4.6vw,56px)">Want to build a <span class="accent">₹100 crore</span> business?</h1>
    <p class="lead">We work with businesses doing ₹10 crore a year or more. Tell us a bit about yours and what's getting in the way. A real person reads every one.</p>
    <ol class="steps"><li>Confirm your turnover band</li><li>Send your business assessment</li><li>Pay the ₹499 assessment fee</li><li>Book a 30-minute discovery call</li></ol>
    <p class="fee"><b>₹499</b> assessment fee, fully refunded if FOICT doesn't accept your application.</p>
  </div>
  <form class="fcard" id="form" novalidate>
    <fieldset id="turnover">
      <legend>Annual turnover</legend>
      <div class="opts">
        <label class="opt"><input type="radio" name="turnover" value="Below ₹10 crore"> Below ₹10 crore</label>
        <label class="opt"><input type="radio" name="turnover" value="₹10–25 crore"> ₹10–25 crore</label>
        <label class="opt"><input type="radio" name="turnover" value="₹25–100 crore"> ₹25–100 crore</label>
        <label class="opt"><input type="radio" name="turnover" value="₹100 crore+"> Above ₹100 crore</label>
      </div>
      <div class="err" id="e-turnover"></div>
    </fieldset>
    <div class="fgrid">
      <div class="f"><label for="name">Your name</label><input type="text" id="name" maxlength="80" autocomplete="name"><div class="err" id="e-name"></div></div>
      <div class="f"><label for="role">Your role</label><input type="text" id="role" maxlength="60" placeholder="Founder, MD, Director" autocomplete="organization-title"><div class="err" id="e-role"></div></div>
      <div class="f"><label for="biz">Business name</label><input type="text" id="biz" maxlength="120" autocomplete="organization"><div class="err" id="e-biz"></div></div>
      <div class="f"><label for="ind">Industry</label><input type="text" id="ind" maxlength="80"><div class="err" id="e-ind"></div></div>
      <div class="f"><label for="phone">Mobile (WhatsApp)</label><input type="tel" id="phone" maxlength="14" inputmode="tel" autocomplete="tel" placeholder="98xxxxxxxx"><div class="err" id="e-phone"></div></div>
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
 "Contact FOICT. Start with the eligibility check, or reach us by phone, WhatsApp or email.",
 phero("Contact", "Talk to FOICT", "The fastest route is the eligibility check: it gets your details to us and books a discovery call. We reply within one working day.") + """
<section class="band"><div class="wrap">
  <div class="grid3" id="contactCards"></div>
  <div class="ctas"><a class="btn ink" href="eligibility.html">Check eligibility</a></div>
</div></section>
""")

# ---------------- LEGAL ----------------
DRAFT = '<p class="draft"><b>Draft for FOICT review.</b> This text was prepared by AmpexWeb as a starting point. Have it reviewed by FOICT\'s legal adviser and fill in the company details before launch.</p>'
LEGAL = {
 "privacy.html": ("Privacy policy", "How FOICT collects, uses and protects information submitted through this website.", """
<p class="upd">Last updated: {d}</p>
<h2>Who we are</h2><p>This website is operated by FOICT (legal entity name and registered address: <span class="pend">to be added</span>). For privacy questions, contact us at the email on our <a href="contact.html">contact page</a>.</p>
<h2>What we collect</h2><p>When you submit the eligibility form we collect your name, role, business name, industry, city, team size, turnover band, mobile number, email address and the challenge you describe. We do not collect payment details on this website.</p>
<h2>Why we use it</h2><ul><li>To assess your application and contact you about it</li><li>To arrange a discovery call</li><li>To send information relevant to your enquiry</li></ul><p>We process this information on the basis of the consent you give when you submit the form, in line with India's Digital Personal Data Protection Act, 2023.</p>
<h2>Who we share it with</h2><p>We do not sell your data. It is stored in tools we use to run the business (for example Google Workspace) and shared only with people at FOICT who need it to respond to you.</p>
<h2>How long we keep it</h2><p>We keep enquiry data for up to 24 months after our last contact, unless you become a client, in which case contract records are kept as the law requires.</p>
<h2>Your rights</h2><p>You can ask to see, correct or delete your data, or withdraw consent, by emailing us. We will respond within 30 days.</p>
<h2>Cookies</h2><p>This website uses no tracking cookies. Fonts are loaded from Google Fonts.</p>"""),
 "terms.html": ("Terms of use", "Terms for using the FOICT website, including how applications and the results guarantee work.", """
<p class="upd">Last updated: {d}</p>
<h2>Use of this website</h2><p>The content on this website is general information about FOICT's services. It is not professional advice for your specific situation.</p>
<h2>Results and guarantee</h2><p>Any guarantee applies only under the written engagement agreement signed between FOICT and the client, which sets out the agreed outcomes, how they are measured and the remedy if they are not met. Nothing on this website creates a guarantee by itself.</p>
<h2>Applications</h2><p>Submitting the eligibility form does not create a contract. FOICT may accept or decline any application.</p>
<h2>Intellectual property</h2><p>Text, graphics and frameworks on this website belong to FOICT and may not be copied for commercial use without permission.</p>
<h2>Governing law</h2><p>These terms are governed by the laws of India. Courts at <span class="pend">city to be confirmed</span> have jurisdiction.</p>"""),
 "refund-policy.html": ("Refund policy", "FOICT's refund policy for the ₹499 assessment fee and the 90-Day Programme.", """
<p class="upd">Last updated: {d}</p>
<h2>₹499 assessment fee</h2><p>If FOICT does not accept your application after reviewing your assessment, the full ₹499 is refunded to the original payment method within <span class="pend">number of</span> working days.</p>
<h2>90-Day Programme: first 15 days</h2><p>If you are not satisfied within the first 15 days of the programme, you can request a full refund of the programme fee by writing to us, under the conditions set out in your signed engagement agreement.</p>
<h2>After 15 days</h2><p>After the first 15 days, refunds and any results-related remedy are governed only by the signed engagement agreement.</p>
<h2>How to request a refund</h2><p>Email us from the address you registered with, giving your business name and payment reference. We confirm receipt within two working days.</p>"""),
}
for f, (t, desc, body) in LEGAL.items():
    PAGES[f] = (t, desc, phero(t, t, desc) + f'<section class="band"><div class="legal">{DRAFT}{body.format(d=TODAY)}</div></section>')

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
    <label for="dTurn" style="margin-top:18px;color:#d6e3dd">Your annual turnover</label>
    <select id="dTurn"><option value="">Select</option><option>Below ₹10 crore</option><option>₹10–25 crore</option><option>₹25–100 crore</option><option>₹100 crore+</option></select>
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
    (OUT / f).write_text(head(f, title, desc) + header(f) + body + FOOT, encoding="utf-8")

(OUT / "assets" / "logo.svg").write_text(LOGO.replace(' aria-hidden="true"', ' xmlns="http://www.w3.org/2000/svg"'), encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
urls = "".join(f"<url><loc>{DOMAIN}/{'' if f == 'index.html' else f}</loc><lastmod>{TODAY}</lastmod></url>" for f in PAGES if f != "404.html")
(OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
(OUT / "manifest.webmanifest").write_text(json.dumps({"name": "FOICT", "short_name": "FOICT", "start_url": "index.html", "display": "standalone", "background_color": "#0b2b25", "theme_color": "#0b2b25", "icons": [{"src": "assets/logo.svg", "sizes": "any", "type": "image/svg+xml"}]}, indent=1))
llms = ["# FOICT", "", "> FOICT (Finding Opportunities in Changing Times) is a growth consultancy for owner-led Indian businesses with ₹10 crore or more in annual turnover. It runs a 90-day, results-measured programme built on three tools: ABC talent segmentation, skill gap analysis and training, and a 360° balanced scorecard tracked weekly against a Day 1 baseline.", "",
        "Key facts:", "- Minimum client size: ₹10 crore annual turnover", "- Assessment fee: ₹499, refunded in full if the application is not accepted", "- Programme refund: full refund if not satisfied within the first 15 days, under the signed engagement terms", "- The client remains responsible for sales and production", "", "## Pages"]
llms += [f"- [{PAGES[f][0]}]({DOMAIN}/{f}): {PAGES[f][1]}" for f in PAGES if f != "404.html"]
(OUT / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8")
print("built", len(PAGES), "pages")
