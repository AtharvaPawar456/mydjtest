# Gap Analysis — HandMadeProjects (lightweight "menu card" platform)

**Date:** 9 Dec 2026 · **Scope:** the public website https://www.handmadeprojects.in/
**Goal:** list every section, feature and sub-feature the platform could add, so you can shortlist items for implementation.
**Rule for every item:** the site must stay a *lightweight menu card*: server-rendered pages, little JavaScript, no accounts, no cart. Visitors understand our services and then contact us on WhatsApp or by phone.

**How to use this file:** tick the **Shortlist** column (`[ ]` → `[x]`) for items you want. Then ask Claude to "implement the shortlisted items in strategy/gap-analysis.md".

---

## 1. Method and legend

**Research:** 50 websites were attempted in 6 groups. **35 were read successfully**; 15 blocked automated reading or were down (see §6). Each site's navigation, item pages, enquiry flow, trust signals, content and page weight were compared with what our code does today. "We have" was checked against the codebase, not guessed.

| Column | Meaning |
|---|---|
| **ID** | Stable reference, e.g. `PD-04` = Project Detail item 4 |
| **We have** | ✅ Yes · 🟡 Partial · ❌ No |
| **Weight** (page cost for the visitor) | **0** = HTML/CSS only · **S** = tiny JS (< 3 KB) or one small query · **M** = new model/admin + template, still server-rendered · **H** = heavy (third-party SDK, accounts, big JS); see §5 |
| **Effort** (to build) | **XS** < 1 h · **S** ≈ half a day · **M** 1–2 days · **L** 3+ days |
| **Priority** (suggested) | **P1** high value, low cost; do first · **P2** worthwhile · **P3** nice to have |

**Site short names used in "Seen on":**
- **Indian project-kit sites:** Nevon = nevonprojects.com · Skyfi = skyfilabs.com · Takeoff = takeoffprojects.com · 1000P = 1000projects.org · EHub = electronicshub.org · ElPro = elprocus.com
- **Maker / tutorial sites:** ArdHub = projecthub.arduino.cc · Adafruit = learn.adafruit.com · RNT = randomnerdtutorials.com · Wokwi = wokwi.com · CDigest = circuitdigest.com
- **STEM / school providers:** STEMp = thestempedia.com · Avish = avishkaar.cc · TryEng = tryengineering.org · Codingal = codingal.com
- **Internships and courses:** Intern = internshala.com · Emertxe = emertxe.com · Kaashiv = kaashivinfotech.com · LetsUp = letsupgrade.in · GfG = geeksforgeeks.org/courses · NPTEL = nptel.ac.in · Coursera = coursera.org · Scaler = scaler.com
- **Events and storefronts:** Evbrite = eventbrite.com · Meetup = meetup.com · Linktree = linktr.ee · Dukaan = mydukaan.io
- **Guidelines:** Google = Google Search Central docs · web.dev = web.dev (Core Web Vitals, LCP) · NNg = nngroup.com · Baymard = baymard.com · WCAG = w3.org/WAI

---

## 2. Top 20 quick wins (best value for the lowest page weight)

| # | ID | Feature | Weight | Effort | Shortlist |
|---|---|---|---|---|---|
| 1 | EN-01 | One WhatsApp message builder for every item (pre-filled with item name, link and audience) | 0 | S | [ ] |
| 2 | PD-01 | "Quick facts" row on every project page (difficulty · build time · cost · level · what's included) | 0 | S | [ ] |
| 3 | PD-06 | "What's included" box (kit / code / report / PPT / support) per project | 0 | S | [ ] |
| 4 | PD-10 | Related projects (same category + audience) at the bottom of project pages | S | S | [ ] |
| 5 | TR-01 | Real testimonials block (name, college/school, city, what they built) | M | S | [ ] |
| 6 | TR-03 | College & school logo wall / "Workshops held at" list | 0 | S | [ ] |
| 7 | PL-01 | Sort on project list (newest · price low→high · easiest first) | S | S | [ ] |
| 8 | PD-08 | FAQ block on project pages (delivery time, support, customisation, viva help) | 0 | S | [ ] |
| 9 | EN-03 | "Request a callback" mini form (name, phone, item, best time) that is saved in admin, with no login | M | S | [ ] |
| 10 | WS-03 | Downloadable 1-page workshop brochure (PDF) per workshop | 0 | S | [ ] |
| 11 | WS-06 | Workshop photo gallery / "Recent sessions" with college name and date | M | S | [ ] |
| 12 | HM-04 | "How it works" 4-step strip on the homepage (Pick → WhatsApp → Confirm → Build/Attend) | 0 | XS | [ ] |
| 13 | PO-01 | Refund / delivery / support policy page, linked from every item page | 0 | S | [ ] |
| 14 | SE-03 | Event JSON-LD for dated in-person workshops (only when a public date/booking page exists) | 0 | S | [ ] |
| 15 | PF-01 | `fetchpriority="high"` on the single hero image of each page + preload | 0 | XS | [ ] |
| 16 | GS-04 | Sticky mobile bottom bar (WhatsApp · Call · Browse) | 0 | S | [ ] |
| 17 | IN-01 | Internship cards: duration · mode · fee/stipend · apply-by · seats | 0 | S | [ ] |
| 18 | CT-04 | Free calculators (resistor colour code, LED resistor, voltage divider) | S | M | [ ] |
| 19 | SE-08 | `llms.txt` + plain-text/Markdown twin of project pages for AI search | 0 | S | [ ] |
| 20 | QR-01 | QR-code posters per workshop/project for college notice boards | 0 | S | [ ] |

---

## 3. What we already have (baseline, checked in code)

| Area | Already live |
|---|---|
| Global | Header search, mega-menu (Projects), dark mode, sticky header, floating WhatsApp/Call buttons, back-to-top, cookie consent (GA4 only after consent), 404/500 pages, privacy & terms pages |
| Homepage | Live hero image rotator, audience bento (College/School), live counts (rounded down, never overstated), workshop teaser |
| Project list | Category chips, hashtag quick filters, audience filter (College/School → level → branch / project type), difficulty and max-cost filters, pagination, AJAX results |
| Project page | Slug URL + canonical, image carousel + gallery + lightbox, components list, documents/downloads, block diagram, YouTube links, difficulty & est. hours fields, audience badges, premium guide CTA, "Stuck? Get guided help" CTA with pre-filled WhatsApp, native share button, Breadcrumb + Product-style JSON-LD |
| College/School hubs | `/college/…`, `/school/…` segment pages with tile grids and empty states |
| Workshops | 28 short (40–60 min) step-by-step workshops, length/topic/audience filters, free-sessions counter, booking via pre-filled WhatsApp + no-JS form fallback, FAQ, Course/FAQ/Breadcrumb JSON-LD, thumbnails |
| Other sections | Internship listing + opportunities + intern profiles, accessories, AI content packs, shops directory, YouTube projects + player, gallery, team + profiles, earn tasks, affiliate page |
| SEO / speed | sitemap.xml (+ images), robots.txt, OG/Twitter tags, ItemList schema, ≤ 60-char titles, 120–155-char descriptions, Tailwind prebuilt CSS, local fonts, WebP covers, CDN-resized images, CLS fixes |

---

## 4. Gap tables by section

### 4.1 Global shell — header, navigation, footer (GS)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| GS-01 | Category-first mega-menu | Group by **technology** (IoT, Arduino, ESP32, AI, PCB) *and* by **branch** (EXTC, EE, CS, Mech) in one menu | Nevon, Takeoff, CDigest | 🟡 (menu by category + audience) | Students search by their branch first; this cuts clicks to the right list | 0 | S | P2 | [ ] |
| GS-02 | Search suggestions | Show top 5 matching titles while typing (server endpoint, debounced) | Nevon, ArdHub | 🟡 (search page only) | Faster finding without leaving the page | S | M | P3 | [ ] |
| GS-03 | "Popular searches" chips | 6–8 fixed chips under the search box (e.g. "ESP32", "Final year", "Class 8 model") | GfG, Intern | ❌ | Helps visitors who don't know what to type | 0 | XS | P2 | [ ] |
| GS-04 | Sticky mobile bottom bar | 3 buttons: WhatsApp · Call · Browse (replaces stacked floating buttons on phones) | Kaashiv, Takeoff | 🟡 (floating icons) | Thumb-reachable main action on mobile; less clutter | 0 | S | P1 | [ ] |
| GS-05 | Footer "services menu" | One footer column per service with 4–5 deep links (Projects, Workshops, Internships, AI content, Shops) | Nevon, CDigest | 🟡 | Every service reachable from every page (menu-card feel) | 0 | XS | P2 | [ ] |
| GS-06 | Announcement bar rotation | Top bar text set from admin (e.g. "Free workshops: 20 left", "New: ESP32 kits") | Skyfi, Codingal | 🟡 (static text) | Promote what's current without a redeploy | S | S | P2 | [ ] |
| GS-07 | Language toggle (Hindi/Marathi headings) | Only key labels + WhatsApp templates, not full translation | Avish (regional), Kaashiv | ❌ | School parents and diploma students in Maharashtra | M | L | P3 | [ ] |
| GS-08 | "Since 20XX · N students helped" trust line in header/footer | One line, real numbers from `site_stats` | Nevon, Takeoff, Emertxe | 🟡 (counts on home/about) | Quick credibility on every page | 0 | XS | P2 | [ ] |
| GS-09 | Breadcrumbs on every inner page | Visible + JSON-LD on list, hub, internship, shop, AI content pages | CDigest, Google | 🟡 (product, workshop, shop) | Orientation + Google breadcrumb display | 0 | S | P2 | [ ] |

### 4.2 Homepage (HM)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| HM-01 | "What do you want?" intent tiles | 6 big tiles: Final-year project · Mini project · School model · Workshop for my college · Internship · AI content for my business | Skyfi, Avish ("How would you prefer to learn?") | 🟡 (College/School bento) | Menu-card entry: each visitor type finds its door in 1 tap | 0 | S | P1 | [ ] |
| HM-02 | Services menu card | One compact card per service with "from ₹…" / "Free" / "Quote" and a single CTA | Dukaan, Linktree, Scaler | ❌ | This *is* the menu card: all offerings at a glance | 0 | S | P1 | [ ] |
| HM-03 | Featured this month | 3–6 hand-picked items set from admin (projects, workshops) | Adafruit ("New guides"), CDigest | 🟡 (workshop teaser) | Freshness; guides first-time visitors | S | S | P2 | [ ] |
| HM-04 | How it works strip | 4 steps: Pick → Message on WhatsApp → We confirm → Build/attend | Takeoff (6-step process), Scaler | ❌ | Removes "how do I even buy/book?" doubt | 0 | XS | P1 | [ ] |
| HM-05 | Testimonials strip | 3 short quotes with name, college/school, city, item | Nevon, Codingal, Emertxe | ❌ | Social proof right where decisions happen | M | S | P1 | [ ] |
| HM-06 | "Workshops held at" logo/name row | Plain text or small logos of colleges/schools served | STEMp, Takeoff | ❌ | Institutional trust for workshop bookers | 0 | S | P1 | [ ] |
| HM-07 | Short founder/maker video (30–60 s) | Click-to-load YouTube facade (thumbnail first, iframe only on click) | Nevon (shorts block), Coursera | ❌ | Human face builds trust; facade keeps page light | S | S | P2 | [ ] |
| HM-08 | "As seen on" / recognition row | Only real items (college certificates, IEEE events, news) | RNT, STEMp, Codingal | ❌ | Credibility, if we have real mentions | 0 | XS | P3 | [ ] |

### 4.3 Project catalogue — listing pages (PL)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| PL-01 | Sort | `?sort=new` · `price` · `-price` · `easy` · `popular` (query string, server-side) | NPTEL, ArdHub ("Trending") | ❌ | Lets budget-limited students see affordable options first | S | S | P1 | [ ] |
| PL-02 | Card facts row | Difficulty · build time · price · level icon on every card | ArdHub, Adafruit, GfG | 🟡 (some badges) | Scan and compare without opening each page | 0 | S | P1 | [ ] |
| PL-03 | Project type filter for college | Hardware · Software · Hybrid · Simulation | Takeoff, Nevon | 🟡 (category chips) | Common student question: "do I need hardware?" | S | S | P2 | [ ] |
| PL-04 | Technology filter | Arduino · ESP32 · Raspberry Pi · Python · ML · MATLAB (from tags) | Nevon, CDigest, Takeoff | 🟡 (hashtag chips per category) | Many students choose by platform they know | S | M | P2 | [ ] |
| PL-05 | "Ready kit" vs "Guide only" tag | Badge per card + filter | Nevon (buy now), Skyfi (kit included) | ❌ | Sets expectations: physical kit or just guidance | 0 | S | P1 | [ ] |
| PL-06 | Result count + active filter summary | "42 projects · EXTC · Beginner · ✕ clear" | Intern, NPTEL | ✅ | — | — | — | — | — |
| PL-07 | Collections / curated lists | "Top 10 IoT final-year projects 2027", "Under ₹2,000", "1-week builds" | 1000P, ElPro, RNT | ❌ | Great SEO landing pages + quick choice for students | 0 | S each | P1 | [ ] |
| PL-08 | Year-based "IEEE/2026-27 titles" page | A dated list of fresh titles each academic year | Takeoff | ❌ | Students search "2026-27 projects" every year | 0 | S | P2 | [ ] |
| PL-09 | Compare 2–3 projects | Static compare page via query string `?ids=1,2,3` (no JS state) | Baymard (comparison), NNg | ❌ | Helps choose between similar ideas | S | M | P3 | [ ] |
| PL-10 | Shortlist ("save for later") | `localStorage` heart icon + "My shortlist" page; no account | Baymard (89% of sites lack guest save), Adafruit (wishlists) | ❌ | Students compare with team-mates; share the list on WhatsApp | S | M | P2 | [ ] |
| PL-11 | Share whole filtered list | "Share this list on WhatsApp" with current filter URL | CDigest share links, Dukaan | ❌ | Group projects are decided in WhatsApp groups | 0 | XS | P2 | [ ] |

### 4.4 Project detail page (PD)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| PD-01 | Quick facts row | Difficulty · build time · price/"from" · level · branch · kit or guide | Coursera hero facts, ArdHub, Codingal | 🟡 (fields exist, scattered) | Answers the 5 key questions above the fold | 0 | S | P1 | [ ] |
| PD-02 | Abstract / problem statement | 3–4 line summary box at top ("Quick answer") | CDigest ("Quick answer"), Nevon (abstract) | 🟡 (inside long info) | Students need an abstract for their synopsis | 0 | S | P1 | [ ] |
| PD-03 | Table of contents | Anchor links to sections, auto from headings | CDigest, RNT, EHub | ❌ | Long pages become navigable | 0 | S | P2 | [ ] |
| PD-04 | Block diagram + circuit diagram slots | Dedicated labelled images (not mixed in gallery) | Nevon, CDigest, EHub | 🟡 (block diagram detected from gallery) | These are what examiners ask for | 0 | S | P2 | [ ] |
| PD-05 | Components table (BOM) | Qty · part · purpose · approx. price; link to accessories page if we sell it | CDigest (Sno/Item/Description), Adafruit (parts link to shop), RNT | 🟡 (list only) | Shows real cost; cross-sells our accessories | 0 | S | P1 | [ ] |
| PD-06 | What's included | Checklist: kit · source code · circuit · report · PPT · video · support days · viva help | Skyfi (kit + content + support), Nevon, Kaashiv | ❌ | The #1 question before buying a project | 0 | S | P1 | [ ] |
| PD-07 | Delivery & support terms | "Ready in N days · shipping/pick-up · N days WhatsApp support" | Nevon (shipping/returns), Baymard (return policy near CTA) | ❌ | Removes risk; 60% of users look for this near the CTA (Baymard) | 0 | XS | P1 | [ ] |
| PD-08 | FAQ (per project or per category) | 4–6 Q&As (customisation, report, viva, delivery, payment) | Skyfi, GfG, Coursera | ❌ (workshops only) | Answers doubts without a WhatsApp round-trip | 0 | S | P1 | [ ] |
| PD-09 | "Customise this project" CTA | Pre-filled WhatsApp: "I want this with changes: …" | Nevon (customised projects), Takeoff | ❌ | Many students need a variation for uniqueness | 0 | XS | P1 | [ ] |
| PD-10 | Related projects | 3–6 cards: same category + audience, then same tags | Nevon, CDigest, Adafruit | ❌ | Keeps visitors browsing; better internal linking for SEO | S | S | P1 | [ ] |
| PD-11 | Code / repo link + ZIP | GitHub link and "Download sample code" | CDigest, RNT ("View raw code") | 🟡 (documents field) | Builds trust that the project really works | 0 | XS | P2 | [ ] |
| PD-12 | Video demo facade | Show thumbnail; load YouTube iframe only on click | Nevon, CDigest, Coursera | 🟡 (YT links) | Video proof without 500 KB+ of YouTube JS on load | S | S | P1 | [ ] |
| PD-13 | Simulation link | Optional "Try it in a simulator" link (e.g. Wokwi/Tinkercad project) | Wokwi | ❌ | Lets students test before buying hardware | 0 | XS | P3 | [ ] |
| PD-14 | Applications / use-cases list | 3–5 bullets of real uses | EHub, CDigest | 🟡 (in free text) | Needed for reports; helps relevance | 0 | XS | P3 | [ ] |
| PD-15 | Print / save as PDF synopsis | Print stylesheet that prints a clean 1–2 page synopsis | Nevon (synopsis download) | ❌ | Students submit synopses; zero JS | 0 | S | P2 | [ ] |
| PD-16 | Last updated date | "Updated Dec 2026" under title | CDigest, EHub, NPTEL | ❌ | Freshness signal for users and search | 0 | XS | P2 | [ ] |
| PD-17 | In-scale / in-use photo | At least one photo of the kit in hand / on a desk | Baymard, NNg | 🟡 | Shows real size and quality | 0 | — (content) | P2 | [ ] |
| PD-18 | Price display rules | "₹X (kit) · ₹Y (guide only)" or "Ask for quote" + what changes price | NNg (price incl. charges), Skyfi ("starts from") | 🟡 (prodcost text) | Clear pricing reduces dead-end enquiries | 0 | S | P1 | [ ] |

### 4.5 College / School hubs (AU)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| AU-01 | Branch landing pages with intro text | 150–250 words per branch + top 10 projects + FAQs | Takeoff, Nevon, 1000P | 🟡 (segment pages, short text) | Ranks for "EXTC final year projects" type searches | 0 | S each | P1 | [ ] |
| AU-02 | Grade-band pages for school (Class 5–7, 8–10, 11–12) with curriculum mapping | "Matches CBSE Class 8 Science – Ch. X" tags | STEMp (CBSE/ICSE books), Codingal (grade tabs) | 🟡 (bands exist, no curriculum tags) | Teachers & parents search by class/chapter | 0 | M | P2 | [ ] |
| AU-03 | Science-exhibition guide page | Checklist: pick topic → build → chart → explain to judges | STEMp, Avish (competitions) | ❌ | Seasonal high-traffic need (school exhibitions) | 0 | S | P2 | [ ] |
| AU-04 | "For teachers" page | Bulk kits for a class, lab setup, workshop booking, teacher training | STEMp (AI lab tiers), Avish (classroom bundle) | ❌ | Opens institutional orders | 0 | S | P2 | [ ] |
| AU-05 | Package tier table for schools | Starter / Standard / Lab: students covered, kits, training days → "Request quote" | STEMp (4 tiers) | ❌ | Lets principals compare options quickly | 0 | S | P2 | [ ] |
| AU-06 | Mini-project vs major-project split | Separate entry points for 3rd-year mini and final-year major | Takeoff (UG major/minor), Skyfi | ❌ | Matches how colleges assign projects | 0 | S | P2 | [ ] |

### 4.6 Workshops (WS)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| WS-01 | Upcoming public sessions list | Date · city · venue · seats left, for open (non-campus) sessions | Meetup (date + count cards), Evbrite, Emertxe (schedule table) | ❌ | Individual students can join, not only institutions | M | M | P2 | [ ] |
| WS-02 | Workshop bundles | "Pick 3 workshops = half-day event" combos with suggested order | STEMp (tiers), Skyfi (Organise Training) | ❌ | Colleges often book a half-day/1-day event | 0 | S | P2 | [ ] |
| WS-03 | Brochure PDF per workshop | 1-page PDF (steps, kit, outcomes, requirements) generated once at build | Codingal ("Download curriculum"), Scaler (brochure) | ❌ | Coordinators forward it to HOD/principal for approval | 0 | S | P1 | [ ] |
| WS-04 | Certificate sample + verification | Sample certificate image; `/verify/<code>/` page listing name, workshop, date | NPTEL, Kaashiv (QR verify), Skyfi | ❌ | Students value certificates; verification builds trust | M | M | P2 | [ ] |
| WS-05 | Institution requirements checklist (public) | Projector, sockets, Wi-Fi, lab, students per kit | Emertxe, STEMp (infrastructure) | 🟡 (data exists, internal) | Coordinators prepare the room in advance | 0 | XS | P1 | [ ] |
| WS-06 | Past sessions gallery | Photos with college name, date, count of students | STEMp (school gallery), Avish | ❌ | Strongest proof that workshops really happen | M | S | P1 | [ ] |
| WS-07 | Workshop feedback quotes | 1–2 quotes per workshop from coordinators/students | Codingal, Emertxe | ❌ | Social proof on the booking page | M | S | P2 | [ ] |
| WS-08 | Pre-workshop setup guide | "Install these before we come" page per laptop workshop | Codingal (FAQ), NPTEL (prerequisites) | 🟡 (prerequisites list) | Avoids lost time on the day | 0 | S | P2 | [ ] |
| WS-09 | Event JSON-LD | Only for dated, in-person, publicly bookable sessions with a booking URL | Google (Event rich results available in India) | ❌ | Can show in Google event results | 0 | S | P3 | [ ] |
| WS-10 | Add-to-calendar link | `.ics` download / Google Calendar link for confirmed sessions | Evbrite, Meetup | ❌ | Fewer no-shows | 0 | S | P3 | [ ] |
| WS-11 | Grade/age band chips | "Class 5–7 · Class 8–10 · Diploma · BE" chips on cards | Codingal, NPTEL (level) | 🟡 (level list text) | Faster scanning | 0 | XS | P2 | [ ] |

### 4.7 Internships (IN)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| IN-01 | Decision fields on the card | Duration · mode (online/offline) · fee/stipend · start date · apply-by · openings | Intern, Emertxe (Last date/Duration table), NPTEL | 🟡 | Students decide from the card | 0 | S | P1 | [ ] |
| IN-02 | Schedule table | Next batches: track · last date · duration · register | Emertxe | ❌ | Simple, scannable, no JS | 0 | S | P1 | [ ] |
| IN-03 | No-login apply form | Name · phone · college · branch · semester · track · WhatsApp-consent checkbox | Emertxe (degree, branch, semester, consent), Avish | ❌ (WhatsApp only) | Collects structured leads without accounts | M | S | P1 | [ ] |
| IN-04 | Sample projects per track | 2–3 example projects interns build, with photo/video | Emertxe (sample projects with videos) | 🟡 (intern profiles) | Shows the outcome of the internship | 0 | S | P2 | [ ] |
| IN-05 | AICTE-mandated internship note | Clear text on duration/credits and the letter we issue (only what we can truthfully offer) | Emertxe (AICTE context), Kaashiv | ❌ | Many students search because the internship is mandatory | 0 | XS | P2 | [ ] |
| IN-06 | Certificate & letter samples | Offer letter + completion certificate sample images | Kaashiv, Intern (perks) | ❌ | Reduces doubts about legitimacy | 0 | XS | P2 | [ ] |
| IN-07 | Alumni wall | Past interns: name, college, what they built (links to profiles) | Emertxe (testimonials with batch/college) | 🟡 (intern profiles) | Peer proof | 0 | S | P2 | [ ] |
| IN-08 | Filters | Track · mode · duration via query string | Intern, NPTEL | 🟡 | Useful once there are 10+ listings | S | S | P3 | [ ] |

### 4.8 Other services — Accessories, AI content, Shops (SV)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| SV-01 | Accessories: "Used in these projects" | Each component links back to projects that use it (and vice versa) | Adafruit ("Related Guides to the Product") | ❌ | Cross-links catalogue and store both ways | S | S | P2 | [ ] |
| SV-02 | Accessories: stock / availability label | "In stock · Order on WhatsApp · Usually ships in N days" | NNg (availability), Baymard | ❌ | Avoids asking for unavailable parts | 0 | XS | P2 | [ ] |
| SV-03 | AI content: pack comparison table | Basic/Standard/Premium side-by-side (images, price per image, delivery time) | Dukaan (plan table), STEMp tiers | 🟡 (separate cards) | Faster choice for businesses | 0 | S | P2 | [ ] |
| SV-04 | AI content: before/after samples | Original photo vs AI output pairs | Dukaan (showcase), Scaler (proof blocks) | ❌ | Proof of quality sells the service | 0 | S | P1 | [ ] |
| SV-05 | AI content: turnaround & revisions | "Delivery in N days · N free revisions · formats" | Dukaan, Scaler | ❌ | Clear service terms | 0 | XS | P1 | [ ] |
| SV-06 | Shops: map link + timings + "Open now" | Google Maps link, hours, WhatsApp per shop | Dukaan, Meetup (city) | 🟡 | Local visitors act immediately | 0 | S | P2 | [ ] |
| SV-07 | Single "All services" page | Linktree-style list of every service with one button each, shareable | Linktree | ❌ | One link to put in Instagram/WhatsApp bio | 0 | XS | P1 | [ ] |

### 4.9 Media — YouTube, Gallery (MD)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| MD-01 | YouTube facade everywhere | Thumbnail + play button; iframe only after click (site-wide partial) | web.dev (reduce JS), CDigest | 🟡 (video player page) | Big speed gain on pages with videos | S | S | P1 | [ ] |
| MD-02 | Gallery albums | Albums by type: Workshops · Student builds · Kits · Exhibitions | STEMp, Avish | 🟡 (single gallery) | Easier to show the right proof | M | S | P2 | [ ] |
| MD-03 | Video chapters / timestamps | Step timestamps under each project video | Coursera (module list), RNT | ❌ | Students jump to the step they need | 0 | XS | P3 | [ ] |
| MD-04 | Shorts strip | Latest YouTube Shorts as thumbnails linking out | Nevon (shorts block) | ❌ | Fresh content without hosting video | 0 | S | P3 | [ ] |

### 4.10 Trust and social proof (TR)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| TR-01 | Testimonials model + blocks | Name · college/school · city · item · quote · optional photo; show on home, item pages and workshops | Nevon, Codingal, Emertxe, Scaler | ❌ | The most common trust pattern across all 35 sites read | M | S | P1 | [ ] |
| TR-02 | Google reviews link + rating | Link to our Google Business reviews; show the rating as plain text (no widget) | Takeoff (Google reviews), Kaashiv (4.7/5 Google) | ❌ | Third-party proof, zero JS | 0 | XS | P1 | [ ] |
| TR-03 | Institutions served | List/logos of colleges and schools (with permission) | STEMp, Takeoff, Wokwi (classroom logos) | ❌ | Institutional credibility | 0 | S | P1 | [ ] |
| TR-04 | Honest counters with labels | "190+ projects · 28 workshops · 40+ interns", each saying what it counts | Scaler (stats with source), STEMp | ✅ (live, rounded down) | — (warning: TryEng shows "0" counters; KaaShiv's numbers conflict, so ours must stay real) | — | — | — | — |
| TR-05 | Founder / maker box | Photo, 1-line credential, years of experience, links | Coursera (instructor box), RNT (authors), ElPro (byline) | 🟡 (team page) | People trust people | 0 | XS | P2 | [ ] |
| TR-06 | Case studies | 1-page story: college X → workshop → outcome (photos, numbers) | Scaler (success stories), STEMp | ❌ | Convinces principals and HODs | 0 | S each | P2 | [ ] |
| TR-07 | Guarantee statement | e.g. "Working demo before handover or we fix it free" (only if you commit to it) | Nevon (quality assured), Takeoff, Codingal (money-back) | ❌ | Reduces purchase risk | 0 | XS | P2 | [ ] |
| TR-08 | Business details | Registered name, address, GST/Udyam (if any), years active | Nevon (legal footer), Intern (grievance) | 🟡 | Legitimacy for institutional buyers | 0 | XS | P2 | [ ] |

### 4.11 Enquiry and conversion (EN)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| EN-01 | Unified WhatsApp message builder | One helper used by every page: item name, URL, audience, chosen options (kit/guide, date, students) | Kaashiv (prefilled), Takeoff, our workshops | 🟡 (product + workshop only) | Every enquiry arrives with context; fewer back-and-forth messages | 0 | S | P1 | [ ] |
| EN-02 | Enquiry option chips | Before opening WhatsApp: pick "Kit / Guide only / Custom", "Deadline", "Budget" → added to message | Avish (checkboxes), Emertxe | ❌ | Richer leads with zero backend | S | S | P2 | [ ] |
| EN-03 | Request-a-callback form | Name · phone · item · best time; saved in admin; email/WhatsApp notify to owner | Scaler, Skyfi, Takeoff, Avish | ❌ (Contactus removed) | Some visitors prefer a call; captures leads when WhatsApp isn't used | M | S | P1 | [ ] |
| EN-04 | Click-to-copy phone/UPI | Copy buttons for phone number and UPI ID (payment after confirmation) | Takeoff (QuickPay) | ❌ | Faster payment step after WhatsApp confirmation | S | XS | P2 | [ ] |
| EN-05 | Enquiry confirmation note | After the WhatsApp button: "WhatsApp will open with your message; we reply within N hours" | NNg (feedback after action) | ❌ | Sets expectation; reduces repeat messages | 0 | XS | P1 | [ ] |
| EN-06 | Office hours + response time | "Replies 9 am–9 pm, usually within 1 hour" near every CTA | Kaashiv, Codingal | ❌ | Builds confidence to message | 0 | XS | P1 | [ ] |
| EN-07 | UTM/source tagging in messages | Add "via: project page / workshop list" to the prefilled text | — (our idea; GA4 already present) | ❌ | Know which pages bring enquiries, without heavy analytics | 0 | XS | P2 | [ ] |
| EN-08 | WhatsApp channel / group invite | "Get new projects weekly" link instead of a newsletter | Intern (WhatsApp channel), CDigest (WhatsApp community) | ❌ | Retention without email tooling | 0 | XS | P2 | [ ] |
| EN-09 | Email newsletter | Monthly digest (Buttondown/Mailchimp form link only) | CDigest, RNT, TryEng | ❌ | Optional; WhatsApp channel likely better for this audience | S | S | P3 | [ ] |

### 4.12 Content and learning (CT)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| CT-01 | Blog / guides section | Short how-tos: "How to choose a final-year project", "How to write a project report" | Nevon, CDigest, EHub, Skyfi | ❌ | Biggest organic-traffic driver on every competitor | M | M | P2 | [ ] |
| CT-02 | Project report / PPT templates | Free downloadable report & PPT templates (DOCX/PPTX) | 1000P (reports), Nevon (synopsis) | ❌ | High-demand free resource; earns links and trust | 0 | S | P1 | [ ] |
| CT-03 | Viva questions per project | 10 likely viva questions + short answers | — (common student need; 1000P/Takeoff hint at docs) | ❌ | Unique value students can't easily find | 0 | S each | P2 | [ ] |
| CT-04 | Calculators | Resistor colour code · LED resistor · voltage divider · battery life (pure JS, < 3 KB each) | CDigest, ElPro | ❌ | Repeat visits + SEO; tiny pages | S | M | P2 | [ ] |
| CT-05 | Learning paths | "Beginner → Intermediate" ordered lists across projects & workshops | Adafruit (series), Coursera (modules) | ❌ | Turns one visit into a journey | 0 | S | P3 | [ ] |
| CT-06 | Glossary | One-line explanations of terms (GPIO, PWM, MQTT, RAG) linked from pages | NNg (explain unknown terms) | ❌ | Helps school students & beginners | 0 | S | P3 | [ ] |
| CT-07 | Competitions / challenges page | Monthly build challenge with WhatsApp submission | Avish, STEMp (Codeavour), CDigest (contests) | ❌ | Community buzz; content for social media | 0 | S | P3 | [ ] |

### 4.13 SEO and discoverability (SE)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| SE-01 | Organization JSON-LD sitewide | Name, logo, phone, sameAs (YouTube, Instagram) | Google (gallery) | 🟡 (site graph in base) | Brand panel signals | 0 | XS | P2 | [ ] |
| SE-02 | Product JSON-LD with price & availability | For items with a fixed price; omit price for quote-only | Google (Product), Baymard | 🟡 | Price shown in search results | 0 | S | P2 | [ ] |
| SE-03 | Event JSON-LD (workshops) | Only for public, dated, in-person sessions with a booking page (IST `+05:30`) | Google (Event) | ❌ | Event rich results are available in India | 0 | S | P3 | [ ] |
| SE-04 | Remove/stop relying on FAQ & Course rich results | Keep FAQ content, but don't expect rich results (FAQ rich results deprecated May 2026; Course info docs removed Sept 2025, per Google's changelog) | Google (changelog) | — | Set expectations; no work wasted | 0 | XS | P3 | [ ] |
| SE-05 | Collection/landing pages for search intents | "Final year projects for EXTC", "IoT projects under ₹2000", "Class 8 working models" | 1000P, Takeoff, ElPro | 🟡 (branch hubs) | Matches how students search | 0 | S each | P1 | [ ] |
| SE-06 | Internal linking blocks | Related projects, "next/previous", hub ↔ item links | CDigest, Adafruit, RNT | 🟡 | Better crawl + longer sessions | S | S | P1 | [ ] |
| SE-07 | Image alt text pass | Descriptive alt for every project image (generated from title + type) | WCAG, Google | 🟡 | Accessibility + image search | 0 | S | P2 | [ ] |
| SE-08 | `llms.txt` + Markdown twins | `/llms.txt` index and `/p/<id>.md` plain versions of project pages | Adafruit (`.md` twins, `/llms.txt`) | ❌ | Visibility in AI assistants/answer engines | 0 | S | P2 | [ ] |
| SE-09 | Google Business Profile link-up | Consistent NAP (name/address/phone) on site + GBP posts for workshops | Takeoff, Kaashiv (Google reviews) | ❌ | Local search ("project kits near me") | 0 | XS | P1 | [ ] |
| SE-10 | Search Console / Bing verification | Env vars already supported — needs values set on Render | Google | 🟡 (code ready) | Index monitoring | 0 | XS | P1 | [ ] |

### 4.14 Performance — keep it light (PF)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| PF-01 | LCP image hints | `fetchpriority="high"` + no lazy on the single hero image; preload it | web.dev (Optimize LCP) | 🟡 | LCP target ≤ 2.5 s on mobile | 0 | XS | P1 | [ ] |
| PF-02 | Run `collectstatic` on Render | Set build command (enables hashed, compressed, 1-year-cached CSS/JS) | web.dev | 🟡 (fallback active) | Faster repeat visits; less bandwidth | 0 | XS (dashboard) | P1 | [ ] |
| PF-03 | Font Awesome subset | Replace full FA CSS/fonts with inline SVG icons used (~40 icons) | web.dev (unused CSS) | ❌ | Removes ~100 KB+ of font/CSS | S | M | P2 | [ ] |
| PF-04 | Real-user Web Vitals | `web-vitals` (~3 KB) → send LCP/INP/CLS to GA4 after consent | web.dev (Vitals) | ❌ | Know real phone performance (75th percentile) | S | S | P2 | [ ] |
| PF-05 | Page weight budget check | CI/test that fails if a page > X KB or > N requests | web.dev | ❌ | Prevents the site getting heavy over time | 0 | S | P2 | [ ] |
| PF-06 | Service worker for offline/fast repeat | Tiny SW caching CSS/fonts + `offline.html` (template exists, unused) | web.dev | 🟡 (offline page only) | Faster repeat visits on 3G/4G; offline fallback | S | M | P3 | [ ] |
| PF-07 | Keep-warm ping for Render free plan | External uptime ping every 10–14 min to reduce cold starts (check Render's terms first) | — (Render free plan spins down) | ❌ | Avoids 50 s first load after idle | 0 | XS | P2 | [ ] |
| PF-08 | AVIF for big photos | Serve AVIF with WebP fallback via `<picture>` for hero/workshop images | web.dev (modern formats) | 🟡 (WebP) | 20–30% smaller images | 0 | S | P3 | [ ] |

### 4.15 Accessibility (AC)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| AC-01 | Skip-to-content link | First focusable link jumps to `<main>` | WCAG | ❌ | Keyboard & screen-reader users | 0 | XS | P2 | [ ] |
| AC-02 | Visible focus styles audit | Every button/link/chip shows a clear focus ring | WCAG | 🟡 | Keyboard navigation | 0 | S | P2 | [ ] |
| AC-03 | Contrast audit (light + dark) | Check all badge/chip colours ≥ 4.5:1 | WCAG | 🟡 (spot-fixed) | Readability for everyone | 0 | S | P2 | [ ] |
| AC-04 | Form labels + error text | Every input labelled; errors described in text | WCAG | 🟡 | Usable forms (callback/apply) | 0 | XS | P2 | [ ] |
| AC-05 | Reduced-motion respect | Pause hero rotator when `prefers-reduced-motion` | WCAG | ✅ (hero rotator, filters, product page) | — | — | — | — | — |

### 4.16 Policies and legal (PO)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps the viewer | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| PO-01 | Refund & cancellation policy | Kits, guides, workshops, AI packs: what's refundable and when | Nevon, Skyfi, RNT | ❌ | Required for trust (and for payment gateways later) | 0 | S | P1 | [ ] |
| PO-02 | Delivery / shipping policy | Timelines, pick-up option, courier, damaged-item rule | Nevon (shipping/returns) | ❌ | Answers "when will I get it?" | 0 | XS | P1 | [ ] |
| PO-03 | Academic-integrity note | "We guide and supply kits; students must understand and present their own work" | Takeoff (disclaimer) | ❌ | Protects reputation with colleges | 0 | XS | P2 | [ ] |
| PO-04 | Grievance / contact officer | Name + email for complaints | Intern (grievance redressal), RNT (complaints) | ❌ | Expected by Indian institutional buyers | 0 | XS | P3 | [ ] |
| PO-05 | Affiliate disclosure | One line where affiliate/earn links appear | EHub, RNT | ❌ | Transparency | 0 | XS | P3 | [ ] |

### 4.17 Admin and operations, lightweight (AD)

| ID | Feature | Sub-feature / exactly what | Seen on | We have | Why it helps | Weight | Effort | Priority | Shortlist |
|---|---|---|---|---|---|---|---|---|---|
| AD-01 | Leads inbox in admin | Callback/apply submissions list with status (new/contacted/won) | Scaler, Avish (forms) | ❌ | Never lose a lead | M | S | P1 (if EN-03/IN-03) | [ ] |
| AD-02 | Featured/ordering switches | "Feature on home" + sort order for projects/workshops in admin | Adafruit, CDigest | 🟡 (workshops sort_order) | Curate the menu without code | M | S | P2 | [ ] |
| AD-03 | Free-workshop counter in admin list | Edit used/total from the list view | — | 🟡 | One-click updates after each session | 0 | XS | P3 | [ ] |
| AD-04 | Broken-link / missing-image report | Management command that lists items with missing images, docs or videos | — | 🟡 (QA scripts in scratchpad) | Keeps the menu tidy | 0 | S | P3 | [ ] |

---

## 5. Heavy features — not recommended, with lightweight alternatives

| ID | Heavy feature (seen on) | Why it's heavy | Lightweight alternative | Alt. ID | Shortlist |
|---|---|---|---|---|---|
| HV-01 | Cart + online checkout (Dukaan, Nevon buy-now, GfG) | Payment SDKs, order states, refunds, security | Pre-filled WhatsApp + UPI ID copy after confirmation | EN-01, EN-04 | [ ] |
| HV-02 | User accounts / login (Intern, LetsUp, Skyfi, Coursera) | Auth, passwords, privacy duties | `localStorage` shortlist + no-login forms | PL-10, IN-03 | [ ] |
| HV-03 | Live-chat SDK (Takeoff-style popups) | 200–500 KB JS, privacy | WhatsApp button + office hours + response time | EN-05, EN-06 | [ ] |
| HV-04 | Comment systems (RNT, EHub, CDigest) | Spam moderation, JS, accounts | Curated testimonials + WhatsApp feedback | TR-01 | [ ] |
| HV-05 | LMS / course player (STEMp, Codingal, Coursera) | Video hosting, progress tracking | YouTube (facade) + step lists + PDF brochures | MD-01, WS-03 | [ ] |
| HV-06 | Embedded simulators (Wokwi) | Large JS on our page | Link out to a simulator project | PD-13 | [ ] |
| HV-07 | Full-screen popups / subscribe overlays (Skyfi, Takeoff, EHub) | Annoying, hurt INP/CLS | Announcement bar + WhatsApp channel link | GS-06, EN-08 | [ ] |
| HV-08 | Carousels of stock testimonials (LetsUp) | JS, fake-looking | Static grid of 3 real quotes | TR-01 | [ ] |
| HV-09 | Ticketing / seat booking (Evbrite, Meetup) | Payments, QR check-in | Public sessions list + WhatsApp booking + `.ics` link | WS-01, WS-10 | [ ] |
| HV-10 | Live Google-reviews widget | Third-party JS | Plain-text rating + link to Google reviews | TR-02 | [ ] |
| HV-11 | Multi-subdomain shop/community/help (Avish, STEMp) | Maintenance, split SEO | Single domain, sections as pages | — | [ ] |

---

## 6. Sites researched (50 attempted · 35 read)

| # | Site | Group | Status | Key takeaways for us |
|---|---|---|---|---|
| 1 | nevonprojects.com | Indian project kits | ✅ Read (+ project page) | Tech/branch mega-menu; abstract + components + block diagram + synopsis download; customised-project CTA; reviews; shipping/warranty policies |
| 2 | skyfilabs.com | Indian kits/courses | ✅ Read | Domain grid; "starts from ₹" cards; kit+content+support inclusions; FAQ; callback form; Request Workshop; certificate verification; heavy popups |
| 3 | takeoffprojects.com | Indian projects | ✅ Read (homepage) | Huge mega-menu by level/branch; yearly IEEE titles; sticky Call/WhatsApp; 6-step process; college logo wall; Google reviews popup (heavy) |
| 4 | 1000projects.org | Free project lists | ✅ Read (summary) | SEO-first long title lists by subject; reports/source-code promise; very large HTML |
| 5 | kspelectronics.in | Indian kits | ❌ 403 | — |
| 6 | edgefxkits.com | Indian kits | ❌ Connection refused | — |
| 7 | electronicshub.org | Tutorials | ✅ Read (+ project page) | TOC, circuit, components with buy links, code, video, related posts; affiliate disclosure |
| 8 | elprocus.com | Tutorials | ✅ Read | Category menu; calculators; author bylines; light theme |
| 9 | engineersgarage.com | Tutorials | ❌ 403 | — |
| 10 | hackster.io | Maker platform | ❌ 403 | — |
| 11 | instructables.com | Maker platform | ❌ JS shell only | — |
| 12 | projecthub.arduino.cc | Maker platform | ✅ Read (listing) | Product / type / difficulty filters; "Trending" sort; type labels on cards |
| 13 | learn.adafruit.com | Maker platform | ✅ Read (+ guide) | Level tags; parts link to shop and back ("Related guides"); series; `.md` twins + `/llms.txt`; light |
| 14 | learn.sparkfun.com | Maker platform | ❌ 403 | — |
| 15 | randomnerdtutorials.com | Tutorials | ✅ Read (+ tutorial) | TOC; parts list; wiring tables; raw code link; "What to read next"; author credits; refunds/complaints links |
| 16 | tinkercad.com/learn | Learning | ❌ JS shell only | — |
| 17 | wokwi.com | Simulator | ✅ Read (+ project) | Board tiles; featured projects; save/share; simulator is the heavy part |
| 18 | circuitdigest.com | Tutorials | ✅ Read (+ project) | Breadcrumbs; "Quick answer" box; components table; GitHub + ZIP; share links incl. WhatsApp; contests; calculators |
| 19 | thestempedia.com | STEM schools | ✅ Read (+ AI-lab page) | School package tiers → "Request a Quote"; CBSE/ICSE mapping; teacher training; school gallery & logos; demo form |
| 20 | avishkaar.cc | STEM schools | ✅ Read (redirect) | "How would your child prefer to learn?"; classroom bundle; short call-request form with WhatsApp checkbox; competitions |
| 21 | e-yantra.org | Robotics (IIT-B) | ❌ JS shell only | — |
| 22 | tinkerly.in | STEM kits | ❌ Empty response | — |
| 23 | techienest.in | Workshops | ❌ DNS failure | — |
| 24 | aim.gov.in (ATL page) | Govt programme | ❌ 404 | — |
| 25 | tryengineering.org | IEEE STEM | ✅ Read | Lesson-plan cards; Google-Form sign-up; counters showing 0 (what not to do) |
| 26 | makeblock.com/education | STEM kits | ❌ 404 | — |
| 27 | codingal.com | Kids coding | ✅ Read (+ course) | Course card: age/grade band, lessons, duration, outcomes, "Download curriculum"; sample certificate; free lesson CTA |
| 28 | internshala.com | Internships | ✅ Read (+ detail) | Card fields (stipend, duration, location, skills, badges); detail: start date, apply-by, perks, openings, who can apply; login-gated apply |
| 29 | trainings.internshala.com/iot | Training | ❌ 404 | — |
| 30 | emertxe.com | Internships | ✅ Read (+ detail) | Schedule table (last date, duration, register); no-login form with branch/semester/consent; sample projects with videos; schedule-a-call |
| 31 | kaashivinfotech.com | Internships | ✅ Read (+ landing) | Duration ranges; syllabus links; pre-filled WhatsApp "Ask about fees"; sticky CTA bar; certificate QR verification; conflicting stats (avoid) |
| 32 | letsupgrade.in | Career tracks | ✅ Read (homepage only) | Track table (duration, salary, companies); login-gated; stock testimonial carousel (avoid) |
| 33 | geeksforgeeks.org/courses | Courses | ✅ Read (+ detail) | Category chips; seats-left badge; struck-through price; syllabus accordion; testimonials with "placed at" |
| 34 | nptel.ac.in | Courses (IIT) | ✅ Read (+ IoT course) | Query-string filters + sort; week-wise syllabus; certificate rules & fee stated plainly; verifiable e-certificates; light server-rendered |
| 35 | udemy.com (Arduino course) | Courses | ❌ 403 | — |
| 36 | coursera.org (IoT course) | Courses | ✅ Read | Hero facts row; "What you'll learn"; skills chips; module accordion; instructor box; reviews; FAQ |
| 37 | eventbrite.com | Events | ✅ Read (homepage) | City/category browse; QR check-in & payments (heavy) |
| 38 | meetup.com | Events | ✅ Read (homepage) | Event card: date, organiser, attendee count, free/paid badge |
| 39 | scaler.com | Courses | ✅ Read (homepage) | Request-a-callback + brochure; stats with cited source; success stories; WhatsApp in footer |
| 40 | linktr.ee | Link-in-bio | ✅ Read (thin) | One shareable page listing every offering as a button |
| 41 | mydukaan.io | WhatsApp storefront | ✅ Read (homepage) | Share-store-on-WhatsApp idea; plan comparison table; "no card needed" reassurance |
| 42 | business.whatsapp.com (catalogs) | WhatsApp | ❌ Redirect → 404 | — |
| 43 | Google: structured-data gallery | SEO reference | ✅ Read | Breadcrumb, Organization, Product, Event, Video, Review are relevant types |
| 44 | Google: Event structured data | SEO reference | ✅ Read | Event rich results available in India; needs public booking URL, physical location, IST offset |
| 45 | Google: Search docs changelog | SEO reference | ✅ Read | FAQ rich results deprecated (May 2026); Course info docs removed (Sept 2025) |
| 46 | web.dev: Core Web Vitals | Performance | ✅ Read | LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 at the 75th percentile |
| 47 | web.dev: Optimize LCP | Performance | ✅ Read | Hero image in HTML, `fetchpriority=high`, no lazy on LCP, defer scripts, small CSS |
| 48 | nngroup.com: product pages | UX reference | ✅ Read | Must-haves: name, images, price incl. charges, availability, clear CTA feedback, related items |
| 49 | baymard.com: product page UX 2026 | UX reference | ✅ Read | Return policy near CTA; guest "save"; in-scale images; price clarity |
| 50 | w3.org WCAG at a glance | Accessibility | ✅ Read | Alt text, keyboard, labels, contrast, focus |

**Coverage caveat:** 15 of 50 sites blocked automated reading (403/404/DNS/JS-only). Findings for some sites come from the homepage only. Competitor numbers (students, schools, ratings) are their own claims and were not verified.

---

## 7. Patterns seen across the research

1. **Category-first navigation** (by technology *and* by branch/grade) is universal; filtering and sorting are rare on Indian kit sites, so ours is already ahead there.
2. **Enquiry happens off-site.** Callback forms, WhatsApp and click-to-call are the norm; almost nobody small runs a real cart.
3. **Item pages win on structure.** The best pages have a facts row, an abstract or "quick answer", a parts table, diagrams, video, a downloadable synopsis or brochure, an FAQ and related items.
4. **Trust comes from proof.** Named testimonials with college and city, institution logos, photo galleries of real sessions, and honest counters. Fake-looking carousels and conflicting stats hurt (LetsUp, KaaShiv, TryEng's "0" counters).
5. **Heaviness comes from extras, not catalogues.** Popups, chat SDKs, login walls, LMS and shops make competitor sites slow. A server-rendered menu card with a few tiny JS helpers is the right model for us.

---

## 8. Shortlist summary (fill in after ticking)

| Priority | IDs you ticked | Notes |
|---|---|---|
| P1 | | |
| P2 | | |
| P3 | | |
