/**
 * FOICT lead capture backend (free, Google Apps Script).
 * Saves every eligibility submission to a Google Sheet and emails FOICT.
 *
 * Setup:
 * 1. Create a Google Sheet named "FOICT Leads" with FOICT's Google account.
 * 2. Extensions > Apps Script. Paste this file. Set NOTIFY_EMAIL below.
 * 3. Deploy > New deployment > Web app. Execute as: Me. Who has access: Anyone.
 * 4. Copy the web-app URL into "lead_endpoint" in client.json, then run: python3 build.py
 */
const NOTIFY_EMAIL = "";           // FOICT inbox that receives new-lead alerts
const SHEET_NAME = "Leads";
const FIELDS = ["turnover", "name", "role", "business", "industry", "phone", "email", "city", "team", "challenge"];
const MAX = { challenge: 1200, default: 120 };

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) || "";
    if (raw.length > 6000) return out_("too_large");
    const d = JSON.parse(raw);

    // validate and clean every field (never trust the browser)
    const clean = {};
    FIELDS.forEach(f => {
      let v = String(d[f] || "").replace(/[\u0000-\u001f]/g, " ").trim();
      v = v.slice(0, MAX[f] || MAX.default);
      if (/^[=+\-@]/.test(v)) v = "'" + v;  // block spreadsheet formula injection
      clean[f] = v;
    });
    if (!/^(\+?91)?[6-9]\d{9}$/.test(clean.phone.replace(/^'/, ""))) return out_("bad_phone");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(clean.email)) return out_("bad_email");
    if (clean.name.length < 2 || clean.business.length < 2) return out_("missing");

    // simple rate limit: one submission per phone per 10 minutes
    const cache = CacheService.getScriptCache();
    const key = "p" + clean.phone.replace(/\D/g, "").slice(-10);
    if (cache.get(key)) return out_("duplicate");

    const qualifies = clean.turnover !== "Below ₹10 crore";
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
    if (sh.getLastRow() === 0) sh.appendRow(["Received", "Qualifies"].concat(FIELDS).concat(["Status"]));
    sh.appendRow([new Date(), qualifies ? "Yes" : "No"].concat(FIELDS.map(f => clean[f])).concat(["New"]));
    cache.put(key, "1", 600);  // only after the lead is safely saved, so a failed try can be repeated

    if (NOTIFY_EMAIL) {
      const body = FIELDS.map(f => f + ": " + clean[f]).join("\n");
      try { MailApp.sendEmail(NOTIFY_EMAIL, (qualifies ? "New qualified lead: " : "New lead (below ₹10 cr): ") + clean.business, body); } catch (_) { /* the lead is already in the sheet */ }
    }
    return out_("ok");
  } catch (err) {
    return out_("error");
  }
}

function out_(status) {
  return ContentService.createTextOutput(JSON.stringify({ status })).setMimeType(ContentService.MimeType.JSON);
}
