# FOICT website: handover

Built by AmpexWeb. A static, multi-page site with no framework and no build server. It runs on any host (Netlify, Vercel, Cloudflare Pages, GitHub Pages, cPanel).

## What's in the folder

| Path | What it is |
|---|---|
| the repo root | **The website. Upload this folder's contents to the host.** |
| `index.html` | Home |
| `solutions.html` | Brand visibility, Build an enterprise, Upgrade to scale |
| `programme.html` | 90-Day Programme, outputs, guarantee, fit |
| `about.html` | Founder and case studies |
| `eligibility.html` | Lead form (turnover check + assessment) |
| `faq.html` | FAQ with Google FAQ markup |
| `contact.html` | Contact details |
| `privacy.html`, `terms.html`, `refund-policy.html` | Legal pages (**drafts, need legal review**) |
| `diagnostic.html` | Interactive growth readiness check (lead magnet, feeds Eligibility) |
| `404.html` | Not-found page |
| `llms.txt` | Plain-language summary for AI search engines (ChatGPT, Perplexity, Google AI) |
| `manifest.webmanifest` | Installable web-app manifest |
| `assets/style.css` | All styles |
| `assets/site.js` | All behaviour + **CONFIG block** |
| `assets/logo.svg`, `og.png` | Placeholder logo mark, social share image |
| `robots.txt`, `sitemap.xml` | SEO files |
| `apps-script/Code.gs` | Free backend: saves leads to Google Sheets and emails FOICT |
| `build.py` | Regenerates all pages from one template. Edit content here, then run `python3 build.py` |

## Go-live checklist

0. **Remove the noindex header.** `vercel.json` currently sends `X-Robots-Tag: noindex, nofollow` so Google ignores the unfinished site. Delete that one header entry on launch day, then submit `sitemap.xml` in Search Console.

1. **Fill CONFIG** at the top of `assets/site.js`: phone, WhatsApp, email, address, Razorpay link, booking link, LinkedIn.
2. **Lead backend**: follow the steps at the top of `apps-script/Code.gs`, then paste the web-app URL into `CONFIG.endpoint`. Test one submission and confirm the row and email arrive.
3. **Domain**: set `DOMAIN` in `build.py` to FOICT's real domain, run `python3 build.py` (updates canonical URLs, sitemap, social tags).
4. **Content FOICT must supply** (marked with yellow "pending" tags on the site):
   - Founder name, photo and bio (`about.html`)
   - Three case studies with real before/after numbers (`about.html`)
   - Exact guarantee remedy if agreed outcomes are missed (`programme.html`)
   - Legal entity name, address, jurisdiction city, refund processing days (legal pages)
   - High-resolution / vector logo (replace `assets/logo.svg`)
5. **Legal review** of the privacy, terms and refund pages.
6. **Search Console**: verify the domain and submit `sitemap.xml`.

## 2026 technology in this build

| Feature | What it does | Fallback |
|---|---|---|
| Cross-document View Transitions | Pages cross-fade like an app; header stays fixed | Normal page load |
| Speculation Rules (prerender) | Pages load before the click, near-instant navigation | Normal load |
| CSS scroll-driven animations | Reading progress bar and card reveals with zero JavaScript | Static, fully visible |
| Animated SVG scenes | GIF-style loops (lighthouse, aircraft build, scale-up, hero flight) at about 5% of GIF weight, sharp at any size | Static frame with reduced motion |
| Growth readiness diagnostic | Interactive 8-question tool, live score, passes turnover into the form | Works offline, no data sent |
| AI-search readiness | llms.txt, Service/Offer, FAQ and Breadcrumb schema | n/a |
| Floating WhatsApp and call dock | Appears automatically once CONFIG has numbers | Hidden |
| Reduced-motion support | All motion stops for users who ask their OS for less motion | n/a |

## Analytics

Free, cookie-free Cloudflare Web Analytics: create a site at dash.cloudflare.com > Web Analytics, copy the token into `CONFIG.cfAnalytics` in `assets/site.js`. Nothing loads until the token is set.

## Audit (Lighthouse, mobile, before launch)

| Page | Performance | Accessibility | Best practices | SEO |
|---|---|---|---|---|
| Home | 95 | 100 | 100 | 100 |
| Solutions | 95 | 100 | 100 | 100 |
| Programme | 95 | 100 | 100 | 100 |
| Eligibility | 92 | 100 | 100 | 100 |

Measured on an uncompressed local server; Vercel adds compression and caching. Fonts are self-hosted (`assets/fonts/`), so no requests go to Google.

## Security notes

- No secrets in the front end. The payment link and Apps Script URL are public by design.
- The form validates every field in the browser **and again in the backend**, blocks spreadsheet formula injection, uses a honeypot plus a time trap against bots, and rate-limits one submission per phone number per 10 minutes.
- No payment data touches the site. Payments go through Razorpay's hosted page.
- Served over HTTPS by any of the hosts above.

## Editing content later

Change text in `build.py`, run `python3 build.py`, re-upload the repo root. Styles live only in `assets/style.css`.
