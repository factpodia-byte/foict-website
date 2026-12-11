/* FOICT site script. One file for every page. */
{
/* ===== CONFIG: the only place to edit before launch. Nothing secret belongs here. ===== */
const CONFIG = {
  phone: "",      // e.g. "+91 98xxx xxxxx"
  whatsapp: "",   // digits with country code, e.g. "9198xxxxxxxx"
  email: "",      // FOICT enquiries inbox
  address: "",    // registered office, one line
  hours: "Monday to Saturday, 10 am to 7 pm IST",
  endpoint: "",   // Google Apps Script web-app URL (see apps-script/Code.gs)
  payLink: "",    // Razorpay payment link for the ₹499 assessment fee
  bookLink: "",   // Cal.com or Google Calendar booking page for the 30-minute call
  linkedin: "",   // company LinkedIn page URL
  cfAnalytics: "" // Cloudflare Web Analytics token (free, no cookies): dash.cloudflare.com > Web Analytics > Add site
};

/* privacy-friendly analytics, loads only once a token is set */
if (CONFIG.cfAnalytics) {
  const a = document.createElement("script");
  a.defer = true; a.src = "https://static.cloudflareinsights.com/beacon.min.js";
  a.setAttribute("data-cf-beacon", JSON.stringify({ token: CONFIG.cfAnalytics }));
  document.head.append(a);
}

const $ = id => document.getElementById(id);
const REDUCED = false; /* illustration loops play on every device, incl. reduced-motion phones (client request) */
const store = { get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch (_) { return null; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (_) {} } };
const el = (tag, text, attrs = {}) => { const n = document.createElement(tag); if (text) n.textContent = text; Object.assign(n, attrs); return n; };
const pending = t => el("span", t || "pending from FOICT", { className: "pend" });

/* year */
document.querySelectorAll("[data-year]").forEach(n => n.textContent = new Date().getFullYear());

/* mobile menu */
const mb = $("menuBtn"), nav = $("nav");
if (mb && nav) {
  mb.addEventListener("click", () => { const o = nav.classList.toggle("open"); mb.setAttribute("aria-expanded", String(o)); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && nav.classList.contains("open")) { nav.classList.remove("open"); mb.setAttribute("aria-expanded", "false"); mb.focus(); } });
}

/* contact details */
const contacts = [
  ["Phone", CONFIG.phone, CONFIG.phone && "tel:" + CONFIG.phone.replace(/\s/g, "")],
  ["WhatsApp", CONFIG.whatsapp && "+" + CONFIG.whatsapp, CONFIG.whatsapp && "https://wa.me/" + CONFIG.whatsapp],
  ["Email", CONFIG.email, CONFIG.email && "mailto:" + CONFIG.email],
  ["Office", CONFIG.address, ""],
  ["LinkedIn", CONFIG.linkedin && "FOICT on LinkedIn", CONFIG.linkedin]
];
const fl = $("contactList");
if (fl) contacts.forEach(([k, v, h]) => {
  const li = el("li");
  if (v) li.append(h ? el("a", k + ": " + v, { href: h, rel: "noopener" }) : el("span", k + ": " + v));
  else li.append(k + " ", pending("pending"));
  fl.append(li);
});
const cc = $("contactCards");
if (cc) {
  contacts.concat([["Hours", CONFIG.hours, ""]]).forEach(([k, v, h]) => {
    const c = el("div", "", { className: "ccard" });
    c.append(el("small", k));
    if (v) c.append(h ? el("a", v, { href: h, rel: "noopener" }) : el("span", v, { className: "v" }));
    else c.append(pending());
    cc.append(c);
  });
}

/* 100-dot engagement grid */
const dots = $("dots");
if (dots) {
  dots.innerHTML = Array.from({ length: 100 }, (_, i) => `<i class="${i < 23 ? "e" : i >= 82 ? "d" : ""}" style="--d:${i * 22}ms"></i>`).join("");
}
/* play-once-when-visible: dot grid fill and number count-ups */
const countUp = n => { const to = +n.dataset.n, suf = n.dataset.s || "", t0 = performance.now(), dur = 1400;
  const step = t => { const k = Math.min(1, (t - t0) / dur), e = 1 - (1 - k) ** 3; n.textContent = Math.round(to * e) + suf; if (k < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step); };
const playOnView = document.querySelectorAll(".dots, [data-n]");
if (!REDUCED && "IntersectionObserver" in window) {
  playOnView.forEach(n => n.classList.add("pre"));
  const viewObs = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return;
    const n = e.target; n.classList.remove("pre"); n.classList.add("on"); if (n.dataset.n) countUp(n); viewObs.unobserve(n); }), { threshold: .35 });
  playOnView.forEach(n => viewObs.observe(n));
}

/* home climb chart */
const s = $("climb");
if (s) {
  const draw = () => {
    const W = s.clientWidth, H = s.clientHeight; if (!W || !H) return;
    const L = 28, R = W - 40, T = 78, B = H - 60;
    const pts = [0, .33, .66, 1].map((t, i) => [L + (R - L) * t, B - (B - T) * [0, .18, .52, 1][i]]);
    const names = W < 440 ? ["Day 1", "Prioritise", "Implement", "Day 90"] : ["Day 1 · Assess", "Prioritise", "Implement", "Day 90 · Review"];
    const path = `M${pts[0][0]},${pts[0][1]} C${pts[0][0] + 80},${pts[0][1]} ${pts[1][0] - 40},${pts[1][1] + 10} ${pts[1][0]},${pts[1][1]} S${pts[2][0] - 50},${pts[2][1] + 30} ${pts[2][0]},${pts[2][1]} S${pts[3][0] - 60},${pts[3][1] + 20} ${pts[3][0]},${pts[3][1]}`;
    let g = "";
    for (let k = 0; k < 5; k++) { const y = T + (B - T) * k / 4; g += `<line x1="${L}" x2="${R}" y1="${y}" y2="${y}" stroke="#ffffff12"/>`; }
    g += `<line x1="${L}" x2="${R}" y1="${B}" y2="${B}" stroke="#ffffff55" stroke-dasharray="4 5"/>`;
    g += `<text x="${L}" y="${B + 26}" fill="#b5afd8" font-size="13">Baseline recorded on Day 1</text>`;
    g += `<path d="${path} L${R},${B} L${L},${B} Z" fill="url(#fillG)"/>`;
    g += `<path class="trail" d="${path}" fill="none" stroke="url(#specG)" stroke-width="4.5" stroke-linecap="round"/>`;
    pts.forEach((p, i) => {
      g += `<circle cx="${p[0]}" cy="${p[1]}" r="8" fill="#16132e" stroke="#f89003" stroke-width="3"/>`;
      const anchor = i === 0 ? "start" : i === 3 ? "end" : "middle";
      g += `<text x="${i === 3 ? p[0] - 18 : p[0]}" y="${i === 3 ? p[1] + 5 : p[1] - 18}" text-anchor="${anchor}" fill="#fff" font-size="14" font-weight="600" style="paint-order:stroke;stroke:#221d45;stroke-width:4px">${names[i]}</text>`;
    });
    const [px, py] = pts[3];
    const PLANE = `<path d="M-18 -2 L12 -6 L18 -3 L12 0 L-18 4 Z" fill="#fff"/><path d="M-4 -4 L-10 -16 L-5 -16 L4 -4 Z M-4 2 L-10 14 L-5 14 L4 2 Z" fill="#dcd8f2"/><path d="M-16 -2 L-20 -8 L-16 -8 L-12 -2Z" fill="#dcd8f2"/>`;
    if (REDUCED) g += `<g transform="translate(${px - 6},${py - 44}) rotate(-28)">${PLANE}</g>`;
    else {
      g += `<circle cx="${px}" cy="${py}" r="8" fill="none" stroke="#f89003" stroke-width="2"><animate attributeName="r" values="8;24" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2s" repeatCount="indefinite"/></circle>`;
      g += `<path id="flight" d="${path}" fill="none" stroke="none"/>`;
      [0, 1.4, 2.8].forEach(b => { g += `<circle r="4" fill="#f89003" opacity=".85"><animateMotion dur="4.2s" begin="${b}s" repeatCount="indefinite"><mpath href="#flight"/></animateMotion><animate attributeName="opacity" values="0;.9;.9;0" dur="4.2s" begin="${b}s" repeatCount="indefinite"/></circle>`; });
      g += `<g><animateMotion dur="7s" repeatCount="indefinite" rotate="auto" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="spline" keySplines=".45 0 .35 1;0 0 1 1"><mpath href="#flight"/></animateMotion><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.08;.74;.82;1" dur="7s" repeatCount="indefinite"/><g transform="translate(0,-14)">${PLANE}</g></g>`;
    }
    g += `<text x="${L}" y="40" fill="#f89003" font-size="13" font-weight="600">Agreed KPIs, tracked weekly</text>`;
    s.innerHTML = `<defs><linearGradient id="specG" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#56c150"/><stop offset=".3" stop-color="#f89003"/><stop offset=".55" stop-color="#f51823"/><stop offset=".78" stop-color="#01c3fe"/><stop offset="1" stop-color="#9701f9"/></linearGradient><linearGradient id="fillG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f89003" stop-opacity=".28"/><stop offset="1" stop-color="#f89003" stop-opacity="0"/></linearGradient></defs>${g}`;
    const tr = s.querySelector(".trail");
    if (tr && !s.dataset.done) {
      const len = tr.getTotalLength(); tr.style.strokeDasharray = len; tr.style.strokeDashoffset = len;
      tr.getBoundingClientRect(); tr.style.transition = "stroke-dashoffset 1.6s ease-out"; tr.style.strokeDashoffset = 0; s.dataset.done = "1";
    }
  };
  const climbObs = new ResizeObserver(draw); climbObs.observe(s);
}

/* aircraft diagram (solutions page) */
const pl = $("plane");
if (pl) {
  const drawPlane = () => {
    const W = pl.clientWidth, H = pl.clientHeight; if (!W || !H) return;
    const cx = W / 2, cy = H / 2, k = Math.min(W / 520, H / 320);
    const P = (x, y) => `${cx + x * k},${cy + y * k}`;
    let g = `<path d="M${P(-220, 0)} Q${P(-230, -22)} ${P(-190, -24)} L${P(200, -20)} Q${P(250, -14)} ${P(255, 0)} Q${P(250, 14)} ${P(200, 20)} L${P(-190, 24)} Q${P(-230, 22)} ${P(-220, 0)}Z" fill="#fcfbff"/>`;
    g += `<path d="M${P(-30, -20)} L${P(-110, -140)} L${P(-70, -140)} L${P(60, -20)}Z M${P(-30, 20)} L${P(-110, 140)} L${P(-70, 140)} L${P(60, 20)}Z" fill="#dcd8f2"/>`;
    g += `<path d="M${P(-190, -20)} L${P(-230, -70)} L${P(-205, -70)} L${P(-160, -20)}Z" fill="#dcd8f2"/>`;
    g += `<rect x="${cx - 70 * k}" y="${cy - 98 * k}" width="${44 * k}" height="${18 * k}" rx="${9 * k}" fill="#f89003"/><rect x="${cx - 70 * k}" y="${cy + 80 * k}" width="${44 * k}" height="${18 * k}" rx="${9 * k}" fill="#f89003"/>`;
    for (let i = 0; i < 9; i++) g += `<circle cx="${cx + (-130 + i * 30) * k}" cy="${cy}" r="${3.5 * k}" fill="#8e89b0"/>`;
    g += `<path d="M${P(214, -8)} Q${P(236, -6)} ${P(240, 0)} L${P(214, 0)}Z" fill="#16132e"/>`;
    const tags = [[1, 214, -38], [2, -50, -92], [3, -112, -128], [4, 34, 40]];
    g = `<g class="cloud b" opacity=".18"><ellipse cx="80" cy="${H * .22}" rx="60" ry="14" fill="#fff"/></g><g class="cloud" opacity=".14"><ellipse cx="200" cy="${H * .8}" rx="80" ry="16" fill="#fff"/></g>` + g;
    for (let i = 0; i < 3; i++) g += `<line class="trailm" x1="${cx - 260 * k}" x2="${cx - 400 * k}" y1="${cy + (i - 1) * 8 * k}" y2="${cy + (i - 1) * 8 * k}" stroke="#f89003" stroke-width="2" opacity=".5"/>`;
    tags.forEach(([n, x, y]) => { g += `<circle class="pulse" style="animation-delay:${n * .5}s" cx="${cx + x * k}" cy="${cy + y * k}" r="15" fill="#e5141e"/><text x="${cx + x * k}" y="${cy + y * k + 5}" text-anchor="middle" font-size="14" font-weight="700" fill="#16132e">${n}</text>`; });
    pl.innerHTML = g;
  };
  const planeObs = new ResizeObserver(drawPlane); planeObs.observe(pl);
}

/* floating WhatsApp / call dock (appears once CONFIG has numbers) */
if (CONFIG.whatsapp || CONFIG.phone) {
  const dock = el("div", "", { className: "dock" });
  if (CONFIG.phone) dock.innerHTML += `<a href="tel:${CONFIG.phone.replace(/\s/g, "")}" aria-label="Call FOICT"><svg viewBox="0 0 24 24" fill="#f89003"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg></a>`;
  if (CONFIG.whatsapp) dock.innerHTML += `<a class="wa" href="https://wa.me/${CONFIG.whatsapp}?text=${encodeURIComponent("Hi FOICT, I'd like to discuss growing my business.")}" rel="noopener" aria-label="Chat with FOICT on WhatsApp"><svg viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2s-1 .2-3.3-.7a11.6 11.6 0 0 1-4.6-4.1c-.3-.5-1.1-1.5-1.1-2.9s.7-2.1 1-2.4a1 1 0 0 1 .8-.4h.6c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.4c-.1.2-.3.3-.1.6a8 8 0 0 0 3.9 3.4c.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l2 .9c.3.1.5.2.5.4.1.1.1.7-.1 1.4z"/></svg></a>`;
  document.body.append(dock);
}

/* sticky mobile CTA, appears after the hero, hidden on the form itself */
if (!document.getElementById("form")) {
  const m = el("a", "Check eligibility", { className: "mcta", href: "eligibility.html" });
  document.body.append(m);
  const onScroll = () => m.classList.toggle("show", scrollY > 520 && innerHeight + scrollY < document.body.scrollHeight - 300);
  addEventListener("scroll", onScroll, { passive: true }); onScroll();
}

/* growth readiness diagnostic */
const dg = $("diag");
if (dg) {
  const AREAS = { people: "People", skills: "Skills", measure: "Measurement", visible: "Visibility", systems: "Systems" };
  const QS = [
    ["people", "I know which people carry the business, and which hold it back.", "Talent segmentation"],
    ["people", "My managers run their teams without me stepping in daily.", "Leadership depth"],
    ["skills", "We know the specific skills our next stage of growth needs.", "Skill gap clarity"],
    ["skills", "Training is planned against growth goals, not ad hoc.", "Training discipline"],
    ["measure", "Every key outcome has one owner and a weekly number.", "Scorecard"],
    ["measure", "We compare this month with a recorded baseline, not memory.", "Baseline"],
    ["visible", "The right buyers find and trust us before our sales team calls.", "Brand visibility"],
    ["systems", "Our software, infrastructure and equipment can handle 2x volume.", "Scale readiness"]
  ];
  const saved = store.get("foict-diag") || {};
  dg.innerHTML = QS.map(([a, q, t], i) => `<div class="q"><p>${q}</p><small>${t} · ${AREAS[a]}</small><div class="seg" role="radiogroup" aria-label="${t}">${[1, 2, 3, 4, 5].map(v => `<label><input type="radio" name="q${i}" value="${v}" ${(saved["q" + i] || 3) === v ? "checked" : ""}>${v}</label>`).join("")}</div><div class="scale-k"><span>Not true</span><span>Fully true</span></div></div>`).join("");
  const BANDS = [
    [40, "Turbulence", "Growth depends on you personally. The fastest gains are in people and measurement."],
    [65, "Climbing, with drag", "The base is there, but gaps in skills or measurement are slowing the climb."],
    [85, "Ready to scale", "Strong foundations. The 90-day programme would focus on the next-stage upgrades."],
    [101, "Cruising altitude", "You run a disciplined business. The opportunity is scale and visibility."]
  ];
  const calc = () => {
    const ans = {}; let tot = 0; const per = {};
    QS.forEach(([a], i) => { const v = +(dg.querySelector(`input[name=q${i}]:checked`)?.value || 3); ans["q" + i] = v; tot += v; (per[a] = per[a] || []).push(v); });
    store.set("foict-diag", ans);
    const score = Math.round((tot - QS.length) / (QS.length * 4) * 100);
    $("dScore").firstChild.textContent = score;
    const b = BANDS.find(x => score < x[0]);
    $("dBand").textContent = b[1]; $("dText").textContent = b[2];
    const rows = Object.entries(per).map(([a, vs]) => [a, Math.round((vs.reduce((x, y) => x + y, 0) - vs.length) / (vs.length * 4) * 100)]);
    $("dBars").innerHTML = rows.map(([a, p]) => `<div><span>${AREAS[a]}</span><i><b class="${p < 50 ? "lo" : ""}" style="width:${Math.max(p, 3)}%"></b></i><span>${p}</span></div>`).join("");
    const weak = rows.slice().sort((x, y) => x[1] - y[1])[0][0];
    const TRACK = { people: "ABC Talent Segmentation", skills: "Skill Gap Analysis and Training", measure: "360° Balanced Scorecard", visible: "Brand visibility", systems: "Upgrade to scale" };
    $("dTrack").textContent = "Start with: " + TRACK[weak];
  };
  dg.addEventListener("change", calc);
  const tv = $("dTurn"), go = $("dGo");
  const setGo = () => { go.href = "eligibility.html" + (tv.value ? "?turnover=" + encodeURIComponent(tv.value) : ""); };
  tv.addEventListener("change", setGo); setGo();
  $("dReset").addEventListener("click", () => { dg.querySelectorAll("input[value='3']").forEach(r => r.checked = true); calc(); });
  calc();
}

/* 90-day phase explorer: slider + tabs stay in sync */
const phx = $("phx");
if (phx) {
  const rng = $("phxRange"), tabs = phx.querySelectorAll("[role=tab]"), panes = phx.querySelectorAll(".phx-p");
  const show = i => {
    rng.value = i; rng.style.setProperty("--p", (i / 3 * 100) + "%");
    tabs.forEach(t => t.setAttribute("aria-selected", String(+t.dataset.i === i)));
    panes.forEach(p => p.hidden = +p.dataset.i !== i);
  };
  rng.addEventListener("input", () => show(+rng.value));
  tabs.forEach(t => t.addEventListener("click", () => show(+t.dataset.i)));
  phx.addEventListener("keydown", e => { if (!e.target.matches("[role=tab]")) return; const i = +rng.value; if (e.key === "ArrowRight") { show(Math.min(3, i + 1)); tabs[Math.min(3, i + 1)].focus(); } if (e.key === "ArrowLeft") { show(Math.max(0, i - 1)); tabs[Math.max(0, i - 1)].focus(); } });
  show(0);
}

/* 95/5 revenue flow */
const flow = $("flow");
if (flow) {
  const ft = flow.querySelectorAll("[role=tab]"), fp = flow.querySelectorAll(".flow-panel > div");
  const pick = k => { ft.forEach(t => t.setAttribute("aria-selected", String(t.dataset.f === k))); fp.forEach(p => p.hidden = p.dataset.f !== k); flow.dataset.on = k; };
  ft.forEach(t => t.addEventListener("click", () => pick(t.dataset.f)));
  pick("m");
}

/* eligibility form */
const form = $("form");
if (form) {
  const msg = $("msg"), started = Date.now();
  const params = new URLSearchParams(location.search);
  const pre = params.get("turnover");
  if (pre) { const r = form.querySelector(`input[name=turnover][value="${CSS.escape(pre)}"]`); if (r) r.checked = true; }
  const val = id => $(id).value.trim();
  const setErr = (id, t) => { const e = $("e-" + id); if (e) e.textContent = t || ""; const f = $(id); if (f && f.tagName !== "FIELDSET") f.setAttribute("aria-invalid", t ? "true" : "false"); };
  let busy = false;
  form.addEventListener("submit", async e => {
    e.preventDefault();
    if (busy) return;
    if ($("website").value) return; /* honeypot: bots fill hidden field */
    const t = form.querySelector("input[name=turnover]:checked");
    const d = { turnover: t ? t.value : "", name: val("name"), business: val("biz"), role: val("role"), phone: val("phone").replace(/[\s-]/g, ""), email: val("email"), industry: val("ind"), city: val("city"), team: val("team"), challenge: val("chal") };
    let ok = true, first = null;
    const need = (id, cond, text) => { setErr(id, cond ? "" : text); if (!cond) { ok = false; first = first || id; } };
    need("turnover", !!d.turnover, "Choose your turnover band.");
    need("name", d.name.length >= 2, "Enter your name.");
    need("biz", d.business.length >= 2, "Enter your business name.");
    need("phone", /^(\+?91)?[6-9]\d{9}$/.test(d.phone), "Enter a valid 10-digit Indian mobile number.");
    need("email", /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d.email), "Enter a valid email address.");
    need("ind", d.industry.length >= 2, "Enter your industry.");
    need("city", d.city.length >= 2, "Enter your city.");
    need("chal", d.challenge.length >= 20, "Describe the challenge in a sentence or two.");
    need("consent", $("consent").checked, "Please agree so we can contact you.");
    if (!ok) { const f = first === "turnover" ? form.querySelector("input[name=turnover]") : $(first); f && f.focus(); return; }

    if (Date.now() - started < 1500) { msg.className = "no"; msg.textContent = "One moment, then press Send again."; return; } /* too-fast bot trap */
    busy = true;
    const btn = form.querySelector("button[type=submit]"); btn.disabled = true; btn.textContent = "Sending…";
    const qualifies = d.turnover !== "Below ₹10 crore";
    const summary = `FOICT assessment\nName: ${d.name} (${d.role || "role not given"})\nBusiness: ${d.business}\nTurnover: ${d.turnover}\nTeam size: ${d.team || "not given"}\nIndustry: ${d.industry}\nCity: ${d.city}\nMobile: ${d.phone}\nEmail: ${d.email}\nChallenge: ${d.challenge}`;
    let saved = false;
    if (CONFIG.endpoint) {
      try { await fetch(CONFIG.endpoint, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain" }, body: JSON.stringify({ ...d, qualifies, page: location.pathname }) }); saved = true; } catch (_) { saved = false; }
    }
    const nodes = [];
    if (qualifies) {
      nodes.push(el("strong", saved ? "Assessment received. You meet the turnover minimum." : "You meet the turnover minimum."));
      nodes.push(el("p", saved ? "Next: pay the ₹499 assessment fee and book your 30-minute discovery call. We reply within one working day." : "Send this assessment to FOICT with a button below, then pay the ₹499 fee and book your call."));
    } else {
      nodes.push(el("strong", "Thank you. FOICT currently works with businesses at ₹10 crore turnover and above."));
      nodes.push(el("p", saved ? "We've kept your details and will share resources suited to your stage." : "Send your details anyway and FOICT will share resources suited to your stage."));
    }
    const row = el("div", "", { className: "row" });
    if (!saved && CONFIG.whatsapp) row.append(el("a", "Send on WhatsApp", { className: "btn", href: "https://wa.me/" + CONFIG.whatsapp + "?text=" + encodeURIComponent(summary), rel: "noopener" }));
    if (!saved && CONFIG.email) row.append(el("a", "Send by email", { className: "btn", href: "mailto:" + CONFIG.email + "?subject=" + encodeURIComponent("FOICT assessment: " + d.business) + "&body=" + encodeURIComponent(summary) }));
    if (!saved) { const c = el("button", "Copy assessment", { className: "btn", type: "button" }); c.addEventListener("click", async () => { try { await navigator.clipboard.writeText(summary); c.textContent = "Copied"; } catch (_) { c.textContent = "Select the text below to copy"; } }); row.append(c); }
    if (qualifies && CONFIG.payLink) row.append(el("a", "Pay ₹499 fee", { className: "btn", href: CONFIG.payLink, rel: "noopener" }));
    if (qualifies && CONFIG.bookLink) row.append(el("a", "Book discovery call", { className: "btn", href: CONFIG.bookLink, rel: "noopener" }));
    if (row.children.length) nodes.push(row);
    if (!saved) nodes.push(el("pre", summary));
    msg.className = qualifies ? "ok" : "no"; msg.replaceChildren(...nodes); msg.focus();
    btn.disabled = false; btn.textContent = "Send my assessment"; busy = false;
    if (saved) form.reset();
  });
}
}
