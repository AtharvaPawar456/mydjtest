"""
Audience taxonomy for the College / School filter (Task 16).

Single source of truth for slugs, labels and icons. Product rows store slugs as
comma-separated strings in ProductBase.audience / .levels / .branches /
.project_types (same convention as `also_in_categories`).

Query-string contract (used by /productlist/, the landing pages and the JS):
    aud=college|school
    level=<level slug>          (repeatable: ?level=diploma&level=be)
    branch=<branch slug>        (college only, repeatable)
    ptype=<project type slug>   (school only, repeatable)
    difficulty=beginner|intermediate|advanced  (repeatable)
    maxcost=<int rupees>
"""

AUDIENCE_COLLEGE = "college"
AUDIENCE_SCHOOL = "school"

AUDIENCES = [
    {"slug": AUDIENCE_COLLEGE, "label": "College student", "short": "College", "icon": "fa-solid fa-graduation-cap"},
    {"slug": AUDIENCE_SCHOOL, "label": "School student", "short": "School", "icon": "fa-solid fa-school"},
]

COLLEGE_LEVELS = [
    {"slug": "diploma", "label": "Diploma", "icon": "fa-solid fa-screwdriver-wrench"},
    {"slug": "be", "label": "Engineering (BE/BTech)", "icon": "fa-solid fa-user-graduate"},
    {"slug": "final-year", "label": "Final-year / Major project", "icon": "fa-solid fa-trophy"},
    {"slug": "pg", "label": "Postgraduate (ME/MTech)", "icon": "fa-solid fa-flask"},
]

SCHOOL_LEVELS = [
    {"slug": "class-1-4", "label": "Class 1–4 (Primary)", "icon": "fa-solid fa-shapes"},
    {"slug": "class-5-7", "label": "Class 5–7 (Middle)", "icon": "fa-solid fa-puzzle-piece"},
    {"slug": "class-8-10", "label": "Class 8–10 (High school)", "icon": "fa-solid fa-atom"},
    {"slug": "class-11-12", "label": "Class 11–12 (Senior)", "icon": "fa-solid fa-microscope"},
]

BRANCHES = [
    {"slug": "computer-it", "label": "Computer / IT", "icon": "fa-solid fa-laptop-code"},
    {"slug": "ai-ds", "label": "AI & Data Science", "icon": "fa-solid fa-brain"},
    {"slug": "extc-ece", "label": "Electronics & Telecom (EXTC/ECE)", "icon": "fa-solid fa-microchip"},
    {"slug": "electrical", "label": "Electrical (EE/EEE)", "icon": "fa-solid fa-bolt"},
    {"slug": "mechanical", "label": "Mechanical", "icon": "fa-solid fa-gears"},
    {"slug": "instrumentation", "label": "Instrumentation", "icon": "fa-solid fa-gauge-high"},
    {"slug": "civil", "label": "Civil", "icon": "fa-solid fa-building"},
    {"slug": "automobile", "label": "Automobile", "icon": "fa-solid fa-car"},
    {"slug": "biomedical", "label": "Biomedical", "icon": "fa-solid fa-heart-pulse"},
]

SCHOOL_PROJECT_TYPES = [
    {"slug": "working-model", "label": "Working model", "icon": "fa-solid fa-gear"},
    {"slug": "craft-art", "label": "Craft / Art", "icon": "fa-solid fa-palette"},
    {"slug": "simple-electronics", "label": "Simple electronics", "icon": "fa-solid fa-lightbulb"},
    {"slug": "coding-for-kids", "label": "Coding for kids", "icon": "fa-solid fa-code"},
]

LEVELS = COLLEGE_LEVELS + SCHOOL_LEVELS

AUDIENCE_SLUGS = {a["slug"] for a in AUDIENCES}
LEVEL_SLUGS = {x["slug"] for x in LEVELS}
COLLEGE_LEVEL_SLUGS = {x["slug"] for x in COLLEGE_LEVELS}
SCHOOL_LEVEL_SLUGS = {x["slug"] for x in SCHOOL_LEVELS}
BRANCH_SLUGS = {x["slug"] for x in BRANCHES}
PROJECT_TYPE_SLUGS = {x["slug"] for x in SCHOOL_PROJECT_TYPES}

# Removed school segments -> where their old /school/<slug>/ URL now points
# (Task 25: the owner removed "science-experiment" and its projects).
RETIRED_SEGMENTS = {("school", "science-experiment"): "/school/"}

_LABELS = {x["slug"]: x["label"] for x in AUDIENCES + LEVELS + BRANCHES + SCHOOL_PROJECT_TYPES}


def label_for(slug: str) -> str:
    return _LABELS.get(slug, slug.replace("-", " ").title())


def split_slugs(raw: str | None) -> list[str]:
    """'a, b ,,c' -> ['a', 'b', 'c'] (lower-cased, order kept, no duplicates)."""
    seen, out = set(), []
    for part in (raw or "").split(","):
        s = part.strip().lower()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out


def join_slugs(slugs) -> str:
    return ",".join(split_slugs(",".join(slugs)))
