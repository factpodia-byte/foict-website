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
| `assets/site.js` | All behaviour (settings come from `client.json`) |
| `assets/logo.svg`, `og.png` | Old logo mark (unused), social share image |
| `robots.txt`, `sitemap.xml` | SEO files |
| `apps-script/Code.gs` | Free backend: saves leads to Google Sheets and emails FOICT |
| `client.json` | **Client details. The only file to edit before launch** |
| `build.py` | Regenerates all pages from one template. Edit content here, then run `python3 build.py` |

## Go-live checklist

1. Fill `client.json` with FOICT's details. Any empty value stays hidden on the site, so visitors never see a "pending" box.
2. Lead backend: follow the steps at the top of `apps-script/Code.gs`, then put the web-app URL in `lead_endpoint`.
3. Founder: `name`, `photo` (put the file in `assets/` and write `/assets/file.webp`), `bio`, `note`.
4. Cases: each entry takes `title`, `before`, `changed`, `after`, `quote`. Use real, approved numbers only.
5. After a lawyer has reviewed the policies, set `legal_reviewed` to `true`.
6. Set `launch` to `true` and run `python3 build.py`. The build stops and lists what is missing, or removes the noindex header.
7. Send one real test lead and confirm the sheet row and the email arrive. Then submit `sitemap.xml` in Search Console.

Internal links use clean URLs (`/about`), so the host must support them. Vercel does, through `cleanUrls`.

## 2026 technology in this build

| Feature | What it does | Fallback |
|---|---|---|
| Cross-document View Transitions | Pages cross-fade like an app; header stays fixed | Normal page load |
| Speculation Rules (prerender) | Pages load before the click, near-instant navigation | Normal load |
| CSS scroll-driven animations | Reading progress bar and card reveals with zero JavaScript | Static, fully visible |
| Animated SVG scenes | GIF-style loops (lighthouse, aircraft build, scale-up, hero flight) at about 5% of GIF weight, sharp at any size | Static frame with reduced motion |
| Growth readiness diagnostic | Interactive 8-question tool, live score, passes turnover into the form | Works offline, no data sent |
| AI-search readiness | llms.txt, Service/Offer, FAQ and Breadcrumb schema | n/a |
| Floating WhatsApp and call dock | Appears automatically once `client.json` has numbers | Hidden |
| Reduced-motion support | All motion stops for users who ask their OS for less motion | n/a |

## Analytics

Free, cookie-free Cloudflare Web Analytics: create a site at dash.cloudflare.com > Web Analytics, copy the token into `cloudflare_analytics_token` in `client.json`. Nothing loads until the token is set.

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
