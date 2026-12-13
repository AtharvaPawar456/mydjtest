# Task 22 — Implement shortlisted gap-analysis features (lightweight "menu card")

Source: user shortlist from `strategy/gap-analysis.md` (IDs below). Constraint: keep pages light —
server-rendered HTML, no new front-end frameworks, tiny vanilla JS only where needed, no fabricated
content (no invented reviews, colleges, prices or counts).

## Decisions (confirmed by user, 2026-12-09)
- Kit default: every existing project = **Guide only**; admin switches individual projects to "Kit + guide".
- Policy: **No refunds** · kits/custom work ready in **5–7 working days** · **30 days** WhatsApp support · workshops reschedulable once. Linked from every item page.
- Content: **I write starter content** (guides, glossary, branch intros, generic viva Qs per category + per-project override, tiers with "Request quote" and no prices, DOCX/PPTX templates). Admin/file-editable. Nothing fake.
- Language toggle: **EN / हिं / मरा for key labels + WhatsApp text only** (pure JS, no reload).

## Technical choices (mechanical — flagged for review)
- Testimonials, past sessions, "workshops held at", featured items, founder video, announcements: admin models/fields; **blocks hide when empty**.
- One `WorkshopSession` model (workshop, institution, city, date, photo, public booking URL) feeds: recent-sessions gallery, "Workshops held at" row, and Event JSON-LD (only future + public + booking URL + in-person).
- QR posters: `segno` (pure Python, no deps) added to `requirements.txt`, SVG rendered server-side + cached.
- Workshop brochure: print-ready `/workshops/<slug>/brochure/` page + committed 1-page PDFs generated locally with Playwright (`manage.py build_brochures`); link falls back to the print page if a PDF is missing.
- Font Awesome subset: self-hosted subset woff2 + CSS built locally with fonttools (dev-only), replacing the cdnjs `all.min.css`; a test fails if any template/Python uses an icon missing from the subset.
- PF-02 (collectstatic on Render) is a dashboard setting I can't change — documented + startup warning stays; **user action**.
- Report/PPT templates generated once locally with python-docx/python-pptx (dev-only) and committed as static files.

## Steps

### A. Foundations (models, data, shared helpers)
- [x] A1 Migration: ProductBase new fields — `offering` (guide/kit/both, default guide), `included` (checklist slugs), `abstract`, `applications`, `bom` (qty|part|purpose|price lines), `circuit_diagram`, `simulation_url`, `viva_qa`, `faq`, `featured`, `updated_at`, `price_note`; Accessories `stock_status`, `ships_in_days`, `used_in` link; Workshop `featured`.
- [x] A2 New models: `Testimonial`, `WorkshopSession`, `SiteAnnouncement`, `SitePolicy` (single row with the policy numbers), `Guide` (blog), `GlossaryTerm`, `Collection`, `LearningPath`; admin for all (featured/ordering switches).
- [x] A3 `enquiry.py`: one WhatsApp message builder (item name · link · audience · optional "customise" note · source page) used by every CTA (EN-01); Hindi/Marathi templates.
- [x] A4 Starter content loaders (management commands + JSON): glossary, guides, branch intros, curriculum tags, viva Qs per category, school tiers, collections, learning paths, competitions.

### B. Global shell (GS)
- [x] B1 GS-01 mega-menu: by technology + by branch groups.
- [x] B2 GS-02 search suggestions endpoint `/search/suggest/?q=` (top 5, debounced JS); GS-03 popular-search chips.
- [x] B3 GS-04 sticky mobile bottom bar (WhatsApp · Call · Browse), replaces floating icons on phones.
- [x] B4 GS-05 footer services menu; GS-08 trust line from `site_stats`.
- [x] B5 GS-06 announcement bar rotation from admin.
- [x] B6 GS-07 language toggle (labels + WhatsApp text).
- [x] B7 GS-09 breadcrumbs (visible + JSON-LD) on all inner pages.

### C. Homepage (HM)
- [x] C1 HM-01 intent tiles; HM-02 services menu card.
- [x] C2 HM-03 featured this month; HM-04 how-it-works strip.
- [x] C3 HM-05 testimonials strip; HM-06 workshops-held-at row; HM-07 founder video facade (hidden until a URL is set).

### D. Project list (PL)
- [x] D1 PL-01 sort; PL-06 result count + active filters + clear.
- [x] D2 PL-02 card facts row; PL-05 kit/guide badge + filter.
- [x] D3 PL-03 project type (hardware/software/hybrid/simulation) + PL-04 technology filters.
- [x] D4 PL-07 collections pages; PL-08 year titles page (2026-27).
- [x] D5 PL-09 compare (?ids=); PL-10 shortlist (localStorage + /shortlist/); PL-11 share list on WhatsApp.

### E. Project detail (PD)
- [x] E1 PD-01 quick facts; PD-02 abstract box; PD-03 table of contents; PD-16 last updated.
- [x] E2 PD-04 block/circuit diagram slots; PD-05 BOM table (links to accessories); PD-17 in-use photo slot.
- [x] E3 PD-06 what's included; PD-07 delivery & support terms; PD-18 price display rules.
- [x] E4 PD-08 FAQ; PD-09 customise CTA; PD-13 simulation link; PD-14 applications list.
- [x] E5 PD-10 related projects; PD-15 print synopsis stylesheet; QR poster page.

### F. Audiences, services, workshops, internships
- [x] F1 AU-01 branch intros; AU-02 grade bands + curriculum tags; AU-06 mini vs major split.
- [x] F2 AU-03 science-exhibition guide; AU-04 teachers page; AU-05 school package tiers.
- [x] F3 SV-01 accessories ↔ projects; SV-02 stock label.
- [x] F4 WS-03 brochure page + PDFs; WS-06 recent sessions; SE-03/WS-09 Event JSON-LD; workshop QR poster.
- [x] F5 IN-01 internship cards: duration · mode · fee/stipend · apply-by · seats (new fields).
- [x] F6 /gallery/ upgrade (user request mid-task): albums — Projects (real project images, captioned, linked) · Workshops (thumbnails) · Sessions (WorkshopSession photos) · Highlights (hero slides); album chips; native `<dialog>` lightbox with caption + "View item"; lazy loading; meaningful alt text.

### G. Content (CT) + policies
- [x] G1 CT-01 guides section (3 starter guides); CT-06 glossary; CT-05 learning paths.
- [x] G2 CT-02 report/PPT templates; CT-03 viva questions; CT-07 competitions page.
- [x] G3 CT-04 calculators (resistor colour code, LED resistor, voltage divider, battery life).
- [x] G4 PO-01/02 policy page (no refunds, delivery, support), linked from every item page + footer.

### H. SEO + performance
- [x] H1 SE-01 Organization check; SE-02 Product JSON-LD (price only when fixed); SE-04 drop FAQ/Course rich-result reliance.
- [x] H2 SE-05 landing pages (via collections); SE-06 internal links; SE-07 alt-text pass.
- [x] H3 SE-08 `/llms.txt` + Markdown twins of project pages.
- [x] H4 PF-01 fetchpriority/preload on hero image; PF-03 Font Awesome subset.
- [x] H5 PF-05 page-weight budget test; PF-06 service worker + offline page.
- [x] H6 Sitemap updated with all new pages.

### I. Verification
- [x] I1 Unit tests for every new view/model/helper; full suite green.
- [x] I2 Playwright pass: all new/changed pages × mobile/desktop × light/dark — no console errors, no 404 assets, no horizontal overflow.
- [x] I3 Page-weight check vs. before (home, list, detail).
- [x] I4 Rebuild CSS; `check --deploy`; summary to user (nothing committed unless asked).

## Policy decisions (user, 2026-12-13)
- [x] Removed "You can cancel before work starts." from the policy page.
- [x] Removed "If we can't deliver, we return the amount paid…" from the policy page. Section heading shortened to "Refunds"; suite re-run: 395 OK.

## Verification notes (2026-12-13)
- Full suite: 395 tests OK (new: test_task22_budget.py — page-weight budget + sitemap coverage).
- Playwright (Edge): 37 pages × mobile/desktop × light/dark — no console errors, no same-origin 404s, no horizontal overflow (fixed: /offline/ lacked an icon link → /favicon.ico 404).
- Page weight vs HEAD (gzipped): HTML +5–9 KB/page, local CSS+JS +9 KB; Font Awesome CDN (~300 KB CSS+fonts) replaced by ~14 KB subset.
- check --deploy (RENDER=true): only W004 (HSTS) and W008 (SSL redirect), both pre-existing; collectstatic on Render is still a user action (PF-02).
