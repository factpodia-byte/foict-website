<!--
Sync Impact Report
Version: template → 1.0.0 (initial ratification)
Principles added: I-VI; sections added: Security Requirements, Stack & Constraints, Development Workflow, Governance
Templates: plan/spec/tasks templates compatible, no edits required
-->
# FOICT Website Constitution

Built and maintained by **AmpexWeb** for client FOICT (Finding Opportunities in Changing Times).

## Core Principles

### I. Static and Framework-Free
The site stays plain HTML, CSS and JS with no framework and no build server. Page content is generated from `build.py`: edit there, then run `python3 build.py`. Never hand-edit generated pages without updating `build.py`.

### II. Client Content Is Never Invented (NON-NEGOTIABLE)
Founder details, case studies, numbers, guarantees and legal entity details come only from FOICT. Anything missing keeps its visible "pending" tag. Legal pages stay marked as drafts until legally reviewed.

### III. SEO and Launch Safety
Canonicals, sitemap, structured data (FAQ) and `llms.txt` stay correct on every change. The `X-Robots-Tag: noindex` header in `vercel.json` stays until launch day and is removed only as an explicit launch task.

### IV. Lead Capture Reliability
The eligibility form and diagnostic must always deliver leads through the Apps Script backend. Any change touching forms includes a test submission confirming the sheet row and email arrive.

### V. Performance and Accessibility
Pages stay light (no heavy libraries), use the self-hosted fonts, and meet WCAG 2.1 AA.

### VI. Private Files Stay Off the Public Site
`.vercelignore` keeps `build.py`, `apps-script`, `README.md`, `.claude`, `.specify` and `specs` out of the deploy. New tooling folders are added there in the same PR.

## Security Requirements (AmpexWeb 16-point checklist, NON-NEGOTIABLE)

Every spec, plan and task that touches an API, auth, data or deployment MUST satisfy all 16 points. `/speckit-checklist` and `/speckit-analyze` MUST flag any gap as CRITICAL.

1. **Hide API keys**: secret keys live only in server-side environment variables. Only publishable/anon keys may reach the browser.
2. **No secrets in Git**: passwords, service-role keys and tokens never enter the repo, commits or PR text. `.env` files holding secrets stay in `.gitignore`.
3. **Lock the admin area**: admin routes check role on the server, not only in the UI.
4. **Proper login**: use the platform auth provider; no home-made session or password logic.
5. **Users see only their own data**: row-level security (or an equivalent server check) on every table and query.
6. **Validate every form input**: schema validation (zod) on the server for every input, never trust the client.
7. **Rate-limit login and public forms** against bots and brute force.
8. **HTTPS everywhere**, with HSTS.
9. **Hash passwords** (handled by the auth provider; never store plain text).
10. **Lock down the database**: least-privilege roles, no public write access, service role used only server-side.
11. **Daily database backups** confirmed before any destructive migration.
12. **Debug mode off** in production.
13. **Hide error details from users**: generic messages in the UI, details only in server logs.
14. **Update old packages**: no known high/critical vulnerabilities at merge time.
15. **Delete unused code**, routes and dependencies.
16. **Run a full security check** before every release.

Points that do not apply to a static site (database, login, password hashing) apply to the Apps Script backend and any future backend instead.

## Stack & Constraints

- Static HTML/CSS/JS, deployed on Vercel (`vercel.json` security headers stay in place)
- Leads: Google Apps Script → Google Sheets + email; validate and rate-limit on the Apps Script side
- Site settings only in the CONFIG block of `assets/site.js`; no secrets there (it is public)

## Development Workflow

1. `/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement` (skip clarify/analyze for small copy changes)
2. One change per branch and per PR.
3. Merge gate: `python3 build.py` runs clean, links and forms checked, no secrets in the diff.

## Governance

This constitution overrides other practices for this repo. Amendments need a PR that updates the version (semantic versioning) and the Sync Impact Report.

**Version**: 1.0.0 | **Ratified**: 2026-12-12 | **Last Amended**: 2026-12-12
