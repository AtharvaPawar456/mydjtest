# Task 14: Next batch of electrical idea entries (JSON + load)

Goal: write more full-detail entries (same schema as `project-ideas/electrical-ideas.json`) for ideas in `project-ideas/electrical-enginnering.md` that have no entry yet (~74 of 101 remain; 27 done in task 13).

## Clarifications needed (defaults in bold; reply "approved" to accept)
- [x] **Q1 – Batch size:** **next 25** now (leaves ~49), or all ~74 in one go, or another number?
- [x] **Q2 – Order:** **follow the order in the .md** (power systems/microgrid first, then solar, converters, drives, EV...), skipping ideas already written (some were renamed, I will match by topic/reference URL).
- [x] **Q3 – Cross-listing:** **tag as `also_in: ["hardware"]`** any idea built on ESP32/Arduino/IoT/sensor/microcontroller hardware; pure power-system, simulation-style and theory/design-study ideas stay electrical-only.
- [x] **Q4 – File:** **append to `project-ideas/electrical-ideas.json`** (single file, idempotent upsert by name) rather than a second file.
- [x] **Q5 – DB load:** **load the new entries into `db.sqlite3` after writing** (backup copy first, same as task 13), since you asked me to run it last time.
- [x] **Q6 – Content quality:** each entry is written from the cited source (title, one-liner, URL) plus standard EE knowledge; I do not re-fetch every page. **OK?**

## Steps
- [x] 1. Get answers to Q1–Q6
- [x] 2. Determine remaining ideas (diff .md list vs JSON entries) and pick the batch
- [x] 3. Write the new entries (abstract, description, features, components, apps, pros/cons, future scope, reference, also_in) to the generator script and regenerate JSON
- [x] 4. Validate JSON (count, no duplicate names, required fields, loader dry-run on scratch DB copy)
- [x] 5. Back up `db.sqlite3`, run `idea-loaded.py` for the file, verify electrical/hardware counts
- [x] 6. Mark checkboxes done, move this file to `ai-space/archive-task/`, update `ai-space/task-index.md`

## Outcome
- 25 new entries appended to `project-ideas/electrical-ideas.json` (now 52 of 101; 49 remain). 12 of the new ones cross-listed to hardware (30 total).
- Validated: no duplicate names, all fields present. Loaded into `db.sqlite3` (backup copy made first): created 25, skipped 27 already-loaded, 0 errors. Counts: electrical=52, hardware listing=101.
- Remaining ideas start with: solar/wind misc, motor drives, EV, wireless power, energy meters, protection, control, DSP, SDR, LoRa/PLC, instrumentation.
