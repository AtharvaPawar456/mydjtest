# Task 11 — Pivot: from "we build it for you" to "we teach you to build it"

**Goal:** Turn the platform from a ready-made-project-for-hire shop into a guided-learning
platform: step-by-step guides, resources, and mentoring across domains (IoT, AI/ML, Web,
Blockchain, etc.), with a freemium layer (free guides + paid premium guides / mentorship).

Approved plan on record: `C:\Users\Atharva Pawar\.claude\plans\glistening-booping-creek.md`

No cart/payment/checkout code exists in the repo today — the old "sale" flow is a WhatsApp CTA
+ a plain-HTML 50/50 "Payment Policy" block on `productinfo.html`. This is a content/copy/data-model
change, not a payment-system teardown. Existing `ProductBase`/`Project_*`/`ProductCategory` schema
and URLs are kept as-is (Python/DB names unchanged) — only user-facing copy and a few additive
fields change, to avoid a risky rename migration across 6 tables and every view/template.

---

## Phase 1 — Messaging & copy pivot

- [x] `welcome.html` — `<title>`/meta description/OG tags reframed to learning/guides framing
- [x] `welcome.html:19-38` hero headline + sub-copy → learning framing ("Learn to build real projects...")
- [x] `welcome.html:34-38` stat row → "250+ Guides & resources" instead of "Projects delivered"; drop "12/7 WhatsApp support" stat
- [x] `welcome.html:88-93` "Need a custom build?" block → "Need a mentor?" pointing at mentorship CTA
- [x] `welcome.html:227-250` About-us stats section → "Genuine projects with after-sale support" → mentoring-outcome framing
- [x] `ProductSection/productinfo.html:432-435` CTA → "Stuck somewhere? Get guided help" (mentorship, not sale)
- [x] `ProductSection/productinfo.html:453-476` Payment Policy block → removed for free guides; simple premium panel for `is_premium` guides
- [x] `ProductSection/productinfo.html:30-53` structured data → `TechArticle` instead of `Product`/`Offer` (keep minimal `Offer` only when premium)
- [x] `productinfo.html` header — added difficulty/est-time/free-premium badges, price only shown when premium, title/meta description reframed
- [x] `mainapp/views/product.py:29-35` `PRODUCT_WHATSAPP_MSG_TEMPLATE` → mentorship-style message
- [x] `mainapp/views/product.py:213-224` SEO keyword list → drop sale-oriented duplicates, add guide/tutorial terms
- [x] `systemsetup/base.html` meta keywords (~line 27) → guide/self-learning framing
- [x] `README.md` top description → "guided-learning platform" framing; fixed stale views-module/migrations note
- [x] Rewrite `systemsetup/aboutus.html` (currently leftover "DigitalAssets" boilerplate) with real mentoring-platform copy
- [x] `systemsetup/dashboard.html` was unreferenced dead code (no view renders it) — deleted instead of rewritten; touched up `herosection.html` (the template actually served at `/dashboard/`) with pivot copy instead

## Phase 2 — Data model additions (additive only)

- [x] Add `is_premium` (BooleanField, default False), `difficulty` (choices: Beginner/Intermediate/Advanced), `est_time_hours` (TextField, free text) to `ProductBase` in `mainapp/models.py`
- [x] `makemigrations`/review migration for all 6 `Project_*` subclasses — `0021_project_craft_difficulty_and_more`, applied to SQLite
- [x] Extend `product_categories_data.py` hashtags/descriptions so AI/ML, Web, Blockchain (Software) and IoT (Hardware) are explicit and prominent; re-ran `seed_product_categories` to sync DB
- [x] Update `mainapp/admin.py` (list_display/list_editable for difficulty/is_premium) + `add_product.html`/`edit_product.html` templates + `admin_views.py` (`addproduct`, `edit_product`) to expose the 3 new fields

Default difficulty confirmed with user: **Intermediate** for all existing rows.

## Phase 3 — Mentorship / premium CTA

- [x] Mentorship-flavored WhatsApp prefill already updated in Phase 1 (`PRODUCT_WHATSAPP_MSG_TEMPLATE`); `contactus.html` copy tightened to lead with mentoring/doubt-solving, no new model
- [x] `productinfo.html`: premium guides show price + "includes 1:1 doubt-support" panel; free guides show "Get Mentorship" CTA + free/premium/difficulty/time badges
- [x] No payment gateway added (price + contact handoff only) — confirmed out of scope per plan

## Phase 4 — Content migration for existing entries

- [x] Data migration `0021` set field defaults on `AddField`, which backfilled all existing rows: verified via shell (`difficulty="intermediate"`, `is_premium=False`, `est_time_hours="*"`) — no separate data migration needed
- [x] No `prodinfo` bodies with explicit "we will build/deliver this for you" language were found in the templates/views touched during Phase 1 — the sale framing lived entirely in template chrome (CTA/payment-policy blocks), not in individual project descriptions, so no per-guide content edits are needed right now

## Phase 5 — Verification

- [x] `makemigrations` + `migrate` on SQLite — applied `0021_project_craft_difficulty_and_more`, no data loss (verified via shell)
- [x] Manual check via Django test client: `/` (200), `/aboutus/` (200), `/contactus/` (200), `/dashboard/` (200); a free `productinfo` page (no "Payment Policy", shows "Free guide") and a premium one (shows "Premium guide" + price, still no "Payment Policy")
- [x] `test_product_media.py` updated (old assertions referenced removed "Payment Policy"/old WhatsApp copy) and passing; full `mainapp.tests` suite: 76 tests, 0 failures. 6 pre-existing `ERROR`s in `test_features.py`/`test_views.py` are a `ManifestStaticFilesStorage` missing-manifest issue (`mainapp/js/ajax-filters.js`) in files untouched by this pivot — confirmed unrelated by tracing the traceback to `productlist.html`/static manifest, not to any pivot change; `collectstatic` itself failed locally on an unrelated Windows file lock on a vendored select2 CSS file. Pre-existing environment/tooling issue, flagged for you — not fixed as part of this task since it's out of scope for the pivot.
- [x] Spot-check `sitemap.xml`/`robots.txt` still resolve — both 200

## Out of scope (per approved plan)

- Renaming Python/DB identifiers (`ProductBase`, `productinfo`, `prodcost`, URL names)
- Full LMS (lessons/quizzes/progress tracking)
- Payment gateway integration
- `EarnTask`, `AccessoriesProd`, `AicontentProd`, `Businesswebinfo` (not touched)
