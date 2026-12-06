# Task 19 — Short, single-topic workshops (40–60 min)

**Request:** make every workshop 40–60 minutes long, focused on one small topic (a "specialization"),
for example "How to make IoT projects" or "Make a local server and host it". Each one should be very basic,
to the point, easy, and taught step by step.

## Current state
- 18 long workshops (3 h → 2-day bootcamps, 6–16 modules with tea/lunch breaks and clock times).
- Data source: `project-ideas/workshop-ideas.json` (not yet committed or deployed, so the old URLs can be replaced without redirects).
- Duration is stored as `duration_hours`; the list page has a "Format" filter (3-hour / half day / 1 day / 2-day) and a hero stat "3 h – 2 days".

## Proposed workshop list (28 sessions, 40–60 min each) — please review

| # | Workshop | For | Min |
|---|----------|-----|-----|
| **IoT & Embedded** ||||
| 1 | How to Make Your First IoT Project (ESP32 + sensor → phone) | College | 60 |
| 2 | Control an LED from Your Phone over Wi-Fi | College, School 8–10 | 45 |
| 3 | Send Sensor Data to a Free Cloud Dashboard | College | 60 |
| 4 | Get Phone Alerts from Your Project (Telegram bot) | College | 45 |
| 5 | Arduino in 45 Minutes: Blink, Button, Buzzer | College, School | 45 |
| 6 | Read Any Sensor: Temperature, Distance and Light | College, School 8–10 | 50 |
| **Software, servers & hosting** ||||
| 7 | Make a Local Server and Host Your Website on It | College | 60 |
| 8 | Put Your Project Online for Free | College | 50 |
| 9 | Git and GitHub in 45 Minutes | College | 45 |
| 10 | Build Your First REST API with Python | College | 60 |
| 11 | Turn a Raspberry Pi into a Home Server | College | 60 |
| **AI** ||||
| 12 | Run an AI Model on Your Own Laptop (no internet) | College | 45 |
| 13 | Build a Simple AI Agent in Python | College | 60 |
| 14 | Chat with Your Own PDF Notes using AI | College | 60 |
| 15 | Prompt Writing Basics for Engineers | College | 40 |
| 16 | Detect Faces and Objects with Python | College | 60 |
| **Electronics & PCB** ||||
| 17 | Soldering Basics: Make a Blinking LED Board | College, School 8–10 | 50 |
| 18 | Use a Multimeter the Right Way | College | 40 |
| 19 | Design Your First PCB in KiCad | College | 60 |
| **Robotics** ||||
| 20 | Make a Motor Move: DC Motor + Driver | College, School 8–10 | 45 |
| 21 | Control a Servo Motor (robot arm basics) | College, School | 40 |
| 22 | Line-Follower Robot: How the Sensor Works | College | 60 |
| **Power & Energy** ||||
| 23 | Solar Panel Basics: Charge a Battery Safely | College, School 8–10 | 45 |
| **School** ||||
| 24 | Electricity Basics: Build Simple Circuits | School 5–7 | 40 |
| 25 | Breadboard Fun: LEDs, Switches and Buzzers | School | 40 |
| 26 | Block Coding with Arduino | School | 45 |
| 27 | How ChatGPT Works, Explained Simply and Safely | School | 40 |
| 28 | Make a Working Model for the Science Exhibition | School | 60 |

## Content shape per workshop (short, step by step)
- Title, one-line tagline, 2–3 line overview.
- **Steps** (4–6), each with minutes adding up to the total; no breaks, no clock times.
- What you'll build (1–2 lines), what to bring / kit per team, prerequisites ("none" where possible).
- 3 learning outcomes, 2 FAQs, 1–2 follow-on catalogue projects.
- Keep: audience / level / branch tags, topic tags, mode, batch size.

## Steps
- [x] 1. Add `duration_minutes` to `Workshop` (migration). `duration_label` shows "45 min"; JSON-LD `timeRequired` becomes `PT45M`. Remove `duration_hours`.
- [x] 2. Replace the "Format" filter with a duration filter (≤ 45 min / 50–60 min); hero stat becomes "40–60 min"; the card and detail chips show "45 min · Step-by-step".
- [x] 3. Simplify the detail page's agenda into a numbered "Step 1…N" list (drop break/clock rendering).
- [x] 4. Write the 28 workshops into `project-ideas/workshop-ideas.json` (sub-agents in parallel, by topic group), then review every entry (minutes add up, plain language, no jargon in school ones).
- [x] 5. `load_workshops --replace`: unpublish/delete the 18 old slugs and load the new ones.
- [x] 6. Update `test_task17_workshops.py` and SEO checks (titles ≤ 60, descriptions 120–155, no duplicates).
- [x] 7. Rebuild CSS, run the full test suite, run a Playwright UI check (list + 3 detail pages × mobile/desktop × light/dark).
- [x] 8. Update `workshops-review.md` for your wording review, then archive the task.

## Decisions (confirmed by user, 2026-12-06)
- Replace the 18 long workshops entirely.
- Approve all 28 as listed; user reviews wording afterwards in `workshops-review.md`.
- Replace the Format filter with a duration filter ("Up to 45 min" / "50–60 min").
- Keep "first 20 free sessions".

## Result
- 28 workshops loaded (18 old ones deleted), 40–60 min each, 4–6 steps whose minutes add up to the total.
- Migration `0028_workshop_duration_minutes` (removes `format`, `duration_hours`); `load_workshops --replace`; multi-audience rows ("college,school").
- List: "Length" filter (Up to 45 min / 50–60 min), hero stat "40–60 min"; detail: numbered "Step by step" list, "N easy steps" chip; JSON-LD `timeRequired` = `PT<min>M`.
- Also: `site.css` link is cache-busted in DEBUG (`asset` tag) — stale-CSS cause of the free-counter colour bug.
- 270 tests pass; SEO: 0 titles > 60, 0 duplicates, all descriptions 120–155; Playwright: 7 pages × mobile/desktop × light/dark, 0 errors, 0 overflow.
- DB backup before load: scratchpad `ws/db.before-task19.sqlite3`; old JSON: scratchpad `ws/workshop-ideas.old-18.json`.
