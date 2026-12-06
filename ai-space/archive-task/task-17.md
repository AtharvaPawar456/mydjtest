# Task 17 — "Workshops" category (college and school workshops)

Status: **done** (2026-12-06)

## Goal
A new **Workshops** section listing hands-on workshops that HandMadeProjects can run on campus for colleges and schools (agentic AI, local AI, IoT, embedded circuits, PCB design, …). The user will review and edit every workshop afterwards, so the content is a **complete, detailed first draft**, stored where it's easy to edit (a JSON file for review plus the Django admin after loading).

## Fields per workshop (draft schema)
| Field | Example |
|-------|---------|
| title, slug, tagline | "Build Your First AI Agent" |
| audience / levels / branches | college · BE/Diploma · Computer, AI-DS, EXTC (same values as Task 16) |
| format and duration | 1 day (6 h) · 2-day bootcamp · 3 h school session |
| mode | on-campus / online / hybrid |
| batch size | 30–60 students |
| prerequisites | basic Python; laptop with 8 GB RAM |
| **topics covered** (modules, each with a duration) | 1. What is an agent? (45 min) 2. Tool calling … |
| hands-on lab and what students build | a research-assistant agent that searches and summarizes |
| take-home | code repo, slides, certificate, kit (if hardware) |
| learning outcomes | 4–6 bullets |
| tools and software | Python, Ollama, LangGraph, VS Code |
| hardware/kit per team | ESP32 dev board, sensors (hardware workshops) |
| institution requirements | lab with power points, projector, Wi-Fi, laptops |
| trainer notes | prep checklist, common pitfalls |
| follow-on projects | links to related catalogue projects (cross-sell) |
| FAQ | 3–4 Q&As |
| pricing | *(decision 2)* |
| image | placeholder until photos exist |

## Draft workshop list (18; final details are written into JSON in step 2)
**College**
1. Agentic AI: build your first AI agent (tool calling, memory, multi-step planning)
2. Local AI: run LLMs on your laptop (Ollama, quantization, private RAG over your notes)
3. RAG and vector databases: chat with your documents
4. Generative AI and prompt engineering for engineers
5. Computer vision with Python and OpenCV (face/object detection, YOLO basics)
6. TinyML and edge AI on ESP32 / Raspberry Pi
7. IoT with ESP32: sensors to cloud dashboard (MQTT, Blynk/ThingSpeak)
8. Embedded circuits and microcontroller fundamentals (GPIO, ADC, PWM, I2C/SPI, UART)
9. PCB design with KiCad: from schematic to a Gerber-ready board
10. Home automation and smart-device prototyping (relays, Wi-Fi control, voice assistants)
11. Robotics: build a line-follower / obstacle-avoider robot
12. Solar and EV power electronics basics (converters, BMS, MPPT demo)
13. Full-stack web app in a day with Django (+ deploy for free)
14. Git, GitHub and portfolio building for final-year projects

**School**
15. Electronics for kids: circuits, LEDs and safe soldering (Class 6–10)
16. Arduino and Scratch-style coding: make it blink, beep and move (Class 5–9)
17. AI for school students: how ChatGPT-like tools work, safely (Class 8–12)
18. Science working models for exhibitions (solar, hydraulics, magnetism) (Class 5–10)

## Steps
- [x] 1. Finalize the schema above and the list (incorporate the user's changes).
- [x] 2. **Content:** write all workshops in full detail to `project-ideas/workshop-ideas.json`, plus a readable `project-ideas/workshops-review.md` for the user to review and edit.
- [x] 3. **Data model:** *(decision 1)*, with migration and admin (inline editing of topics/modules).
- [x] 4. **Loader:** management command `load_workshops` (idempotent, by slug; JSON → DB).
- [x] 5. **Pages:** `/workshops/` listing (College/School switch and topic filter chips reusing Task 16's components, cards with duration, level and mode badges) and `/workshops/<slug>/` detail (module timeline, what students build, requirements, FAQ, related projects, "Book for your institution" WhatsApp CTA with a prefilled message including the workshop name, college and student count). Nav entry, homepage teaser strip, sitemap, Course/Event schema.org JSON-LD.
- [x] 6. Tests; Tailwind rebuild; QA on mobile and desktop in light and dark mode.
- [x] 7. Archive the task and update the index.

## Decisions (answered 2026-12-01)
1. **Storage:** a separate `Workshop` model.
2. **Pricing:** **the first 20 workshops are free** — a community / outreach initiative to teach students. Interpretation: a site-wide setting `FREE_WORKSHOP_SLOTS_TOTAL = 20` plus an admin-editable "free sessions used" counter. While slots remain, cards and detail pages show a "Free — community initiative · N of 20 free sessions left" badge; after that they switch to "Request a quote". Booking is always via the WhatsApp CTA. Wording says "community initiative" rather than "NGO", unless the user confirms a registered NGO name to show.
3. **Order:** write the content now (step 2, in parallel); build the site pages after Task 16.
4. **List:** the 18 workshops above are approved as is.

## Results (2026-12-06)
- `Workshop` + `WorkshopProgram` models (migration 0027), 18 workshops loaded with `python manage.py load_workshops` (idempotent, `--dry-run`).
- `/workshops/` (College/School, topic and length filters with counts) and `/workshops/<slug>/` (agenda timeline, lab, outcomes, kit, requirements, FAQ, follow-on projects, booking form → prefilled WhatsApp, sticky mobile CTA). Trainer notes admin-only.
- Free community initiative: live "N of 20 free sessions left" (admin edits `free_sessions_used`); switches to "Request a quote" at 20/20, including the schema.org offer.
- SEO: titles ≤ 60, descriptions 120–155, Course + FAQPage + BreadcrumbList JSON-LD, sitemap entries; nav, mega-menu, footer and homepage teaser links.
- Reviewed: JSON-LD escapes `<`, `>`, `&`; no stored data server-side from the booking form.
- QA: tests pass; Playwright clean at 390/1440 px, light/dark.
To review: wording of the hero / "How booking works" / teaser; topic grouping (`TOPIC_GROUPS` in `views/workshops.py`); follow-on links only show for exact project-name matches.
