# Task 21 — Gap analysis: lightweight features for the HandMadeProjects "menu card" site

**Request:** research up to 50 websites and write a detailed gap analysis into `strategy/gap-analysis.md`.
List every section, feature and sub-feature the platform could add, in tables, so the user can shortlist items for implementation.
**Constraint:** everything must stay lightweight. The site is a menu card that shows our services; enquiries go to WhatsApp, and there's no heavy app.

## Steps
- [x] 1. Inventory what the platform has today, section by section (routes, templates, models): projects catalogue, college/school hubs, workshops, internships, accessories, AI content, shops, YouTube, gallery, team, earn tasks/affiliate, contact/booking, SEO/performance.
- [x] 2. Research up to 50 sites in 6 groups (exact URLs recorded in the doc):
  - A. Indian project-kit sellers and final-year project sites (~12)
  - B. Global maker/project platforms: Hackster, Instructables, Arduino Project Hub, etc. (~8)
  - C. STEM/robotics workshop and school-lab providers in India (~10)
  - D. Internship and training listings (~5)
  - E. Course/workshop landing pages and booking UX (~7)
  - F. Lightweight / menu-card / catalogue UX and SEO references: Google Search Central, web.dev, NN/g, Baymard, WhatsApp catalogue (~8)
- [x] 3. Write `strategy/gap-analysis.md`:
  - summary
  - one table per site section with these columns: ID · Feature · Sub-feature · Seen on · We have (Yes / Partial / No) · Why it helps the viewer · Weight (page cost) · Effort · Suggested priority
  - cross-cutting tables: trust, SEO, performance, accessibility, conversion via WhatsApp
  - a table of "heavy — not recommended" items (accounts, payments, live chat SDKs, etc.) with lightweight alternatives
  - the list of sites researched
  - a blank "Shortlist" column for the user to tick
- [x] 4. Self-review: every "No"/"Partial" is checked against the code, and every "Seen on" cites a researched site. Then archive the task.

No code changes; this produces a document only.

## Result
- `strategy/gap-analysis.md`: 50 sites attempted, 35 read; feature tables across 17 sections + heavy-items table; quick-win top 20; shortlist columns.
