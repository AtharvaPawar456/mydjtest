"""
Derived "menu card" facts for projects (Task 22).

Everything here is computed from fields that already exist, so the 199
existing projects get sensible, truthful values without manual data entry.
Explicit admin values always win over derived ones.
"""
from __future__ import annotations

import re

# What's-included checklist (PD-06), in display order.
INCLUDED_CHOICES = [
    ("kit", "Ready hardware kit", "fa-solid fa-box-open"),
    ("source-code", "Source code", "fa-solid fa-code"),
    ("circuit", "Circuit / block diagram", "fa-solid fa-diagram-project"),
    ("report", "Project report", "fa-solid fa-file-lines"),
    ("ppt", "Presentation (PPT)", "fa-solid fa-person-chalkboard"),
    ("video", "Demo video", "fa-brands fa-youtube"),
    ("support", "WhatsApp support", "fa-brands fa-whatsapp"),
    ("viva-help", "Viva preparation help", "fa-solid fa-comments"),
]
INCLUDED_LABELS = {slug: label for slug, label, _ in INCLUDED_CHOICES}

SOFTWARE_CATEGORIES = {"software"}
SIMULATION_CATEGORIES = {"simulation"}
# Paper/DIY crafts are neither hardware nor software: no build type, so no misleading "Hardware" badge.
CRAFT_CATEGORIES = {"craft"}

# Technology filter (PL-04): label -> regex matched against title + tags.
TECHNOLOGIES = [
    ("arduino", "Arduino", r"\barduino\b"),
    ("esp32", "ESP32 / ESP8266", r"\besp ?32\b|\besp ?8266\b|\bnodemcu\b"),
    ("raspberry-pi", "Raspberry Pi", r"\braspberry\b|\brpi\b"),
    ("iot", "IoT", r"\biot\b|internet of things|\bmqtt\b|\bblynk\b"),
    ("python", "Python", r"\bpython\b|\bdjango\b|\bflask\b|\bopencv\b"),
    ("ml-ai", "AI / ML", r"\bmachine learning\b|\bml\b|\bai\b|deep learning|\bcnn\b|computer vision|\byolo\b|neural"),
    ("matlab", "MATLAB / Simulink", r"\bmatlab\b|\bsimulink\b"),
    ("web-app", "Web / App", r"\bweb\b|\bandroid\b|\bapp\b|\bflutter\b|\breact\b"),
    ("solar", "Solar / Renewable", r"\bsolar\b|renewable|\bwind\b"),
    ("robotics", "Robotics", r"\brobot|\bdrone\b|\brover\b"),
]
TECH_LABELS = {slug: label for slug, label, _ in TECHNOLOGIES}
_TECH_RE = {slug: re.compile(rx, re.I) for slug, _, rx in TECHNOLOGIES}

BUILD_TYPE_LABELS = {"hardware": "Hardware", "software": "Software", "hybrid": "Hybrid", "simulation": "Simulation"}
SCALE_LABELS = {"mini": "Mini project", "major": "Major project"}

_HW_HINT = re.compile(r"\b(arduino|esp ?32|esp8266|sensor|raspberry|motor|relay|pcb|circuit|robot|module)\b", re.I)
_SW_HINT = re.compile(r"\b(python|django|flask|web|app|android|machine learning|dashboard|database|api|cloud)\b", re.I)


def _blank(v) -> bool:
    return v is None or str(v).strip() in ("", "*")


def haystack(p) -> str:
    return " ".join(str(x) for x in (p.productname, p.prodtags, p.highlighttitle) if not _blank(x))


def technologies(p) -> list[str]:
    text = haystack(p)
    return [slug for slug, rx in _TECH_RE.items() if rx.search(text)]


def build_type(p) -> str:
    if getattr(p, "build_type", ""):
        return p.build_type
    cat = p.category_slug
    if cat in CRAFT_CATEGORIES:
        return ""
    if cat in SIMULATION_CATEGORIES:
        return "simulation"
    text = haystack(p)
    if cat in SOFTWARE_CATEGORIES:
        return "hybrid" if _HW_HINT.search(text) else "software"
    return "hybrid" if _SW_HINT.search(text) and _HW_HINT.search(text) else "hardware"


def scale(p) -> str:
    if getattr(p, "scale", ""):
        return p.scale
    if "school" in p.audience_list and "college" not in p.audience_list:
        return ""
    return "major" if "final-year" in p.level_list else "mini"


def parse_hours(text) -> tuple[int, int] | None:
    """'25-35 hrs' -> (25, 35); '8 hrs' -> (8, 8); unknown -> None."""
    if _blank(text):
        return None
    nums = [int(n) for n in re.findall(r"\d+", str(text))]
    if not nums:
        return None
    return (nums[0], nums[1] if len(nums) > 1 else nums[0])


def price_value(p) -> int | None:
    """Numeric rupee price for premium items, else None (free guide)."""
    if not getattr(p, "is_premium", False) or _blank(p.prodcost):
        return None
    m = re.search(r"\d[\d,]*", str(p.prodcost))
    return int(m.group().replace(",", "")) if m else None


def price_label(p) -> str:
    if getattr(p, "price_note", ""):
        return p.price_note
    v = price_value(p)
    if v is not None:
        return f"₹{v:,}"
    return "Free guide"


def included(p) -> list[str]:
    """Explicit admin list, else a truthful default from what the project actually has."""
    raw = getattr(p, "included", "") or ""
    if raw.strip():
        return [s.strip() for s in raw.split(",") if s.strip() in INCLUDED_LABELS]
    out = []
    if getattr(p, "offering", "guide") == "kit":
        out.append("kit")
    docs = (getattr(p, "documents", "") or "").lower()
    if any(ext in docs for ext in (".zip", "github.com", ".ino", ".py")):
        out.append("source-code")
    if getattr(p, "circuit_diagram", "") or "block" in (p.gallery or "").lower():
        out.append("circuit")
    if ".pdf" in docs or ".doc" in docs:
        out.append("report")
    if ".ppt" in docs:
        out.append("ppt")
    if not _blank(p.ytlinks):
        out.append("video")
    out.append("support")
    return out


def parse_pairs(text) -> list[dict]:
    """'Question? | Answer' lines -> [{'q','a'}]."""
    out = []
    for line in (text or "").splitlines():
        if "|" in line:
            q, a = line.split("|", 1)
            if q.strip() and a.strip():
                out.append({"q": q.strip(), "a": a.strip()})
    return out


def parse_lines(text) -> list[str]:
    return [l.strip(" -•\t") for l in (text or "").splitlines() if l.strip(" -•\t")]


def parse_bom(text) -> list[dict]:
    """'qty | part | purpose | price | acc:12' -> dicts (missing columns blank)."""
    rows = []
    for line in (text or "").splitlines():
        parts = [x.strip() for x in line.split("|")]
        if len(parts) < 2 or not parts[1]:
            continue
        acc = next((x[4:] for x in parts if x.lower().startswith("acc:")), "")
        cols = [x for x in parts if not x.lower().startswith("acc:")] + ["", "", "", ""]
        rows.append({"qty": cols[0], "part": cols[1], "purpose": cols[2], "price": cols[3],
                     "accessory_id": int(acc) if acc.isdigit() else None})
    return rows
