"""
Task 22 content pages: guides (CT-01), glossary (CT-06), learning paths (CT-05),
calculators (CT-04), report/PPT templates (CT-02), build challenge (CT-07),
policies (PO-01/02) and /llms.txt (SE-08).

Everything is server-rendered. Calculators compute in Python from GET params
so they work without JavaScript; a tiny script per calculator only adds live
results.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from django.core.cache import cache
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.templatetags.static import static
from django.utils.safestring import mark_safe
from django.views.decorators.cache import cache_control

from ..enquiry import whatsapp_links
from ..models import GlossaryTerm, Guide, LearningPath, SiteSettings, Workshop
from ..remote_assets import site_image

BRAND = "HandMadeProjects"
DOWNLOADS_DIR = Path(__file__).resolve().parent.parent / "static" / "mainapp" / "downloads"


# ---------------------------------------------------------------- helpers

def _json_ld(*blocks) -> str:
    out = []
    for data in blocks:
        payload = json.dumps(data, ensure_ascii=False)
        payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        out.append(f'<script type="application/ld+json">{payload}</script>')
    return mark_safe("".join(out))


def _abs(request, path: str) -> str:
    return request.build_absolute_uri(path)


def _publisher(request) -> dict:
    return {
        "@type": "Organization",
        "name": BRAND,
        "url": _abs(request, "/"),
        "logo": {"@type": "ImageObject", "url": _abs(request, site_image("mainapp/img/logo-512.png"))},
    }


def reading_minutes(html: str) -> int:
    """Whole minutes at ~200 words per minute (at least 1)."""
    words = len(re.sub(r"<[^>]+>", " ", html or "").split())
    return max(1, math.ceil(words / 200))


# ---------------------------------------------------------------- guides (CT-01)

def guide_list(request):
    guides = list(Guide.objects.filter(is_published=True))
    for g in guides:
        g.minutes = reading_minutes(g.body)
    schema = _json_ld({
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Project guides",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "url": _abs(request, g.get_absolute_url()), "name": g.title}
            for i, g in enumerate(guides, start=1)
        ],
    })
    return render(request, "content/guide_list.html", {"guides": guides, "schema": schema})


def guide_detail(request, slug):
    guide = get_object_or_404(Guide, slug=slug, is_published=True)
    minutes = reading_minutes(guide.body)
    url = _abs(request, guide.get_absolute_url())
    related = Guide.objects.filter(is_published=True).exclude(pk=guide.pk)[:3]
    article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": guide.title,
        "description": guide.summary,
        "datePublished": guide.created_at.isoformat(),
        "dateModified": guide.updated_at.isoformat(),
        "author": {"@type": "Organization", "name": BRAND, "url": _abs(request, "/")},
        "publisher": _publisher(request),
        "image": _abs(request, site_image("mainapp/img/logo-512.png")),
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "wordCount": len(re.sub(r"<[^>]+>", " ", guide.body).split()),
        "inLanguage": "en-IN",
    }
    ctx = {
        "guide": guide,
        "minutes": minutes,
        "related": related,
        "schema": _json_ld(article),
        "contacts": whatsapp_links(kind="service", title=f"Guide: {guide.title}", url=url, source="guide-page"),
        "is_viva_guide": "viva" in guide.slug,
    }
    return render(request, "content/guide_detail.html", ctx)


# ---------------------------------------------------------------- glossary (CT-06)

def glossary(request):
    terms = list(GlossaryTerm.objects.all())
    groups: dict[str, list] = {}
    for t in terms:
        first = t.term[:1].upper()
        groups.setdefault(first if first.isalpha() else "#", []).append(t)
    letters = [{"letter": L, "active": L in groups} for L in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
    page = _abs(request, request.path)
    schema = _json_ld({
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "@id": page,
        "name": "Electronics, IoT and AI glossary for students",
        "url": page,
        "hasDefinedTerm": [
            {"@type": "DefinedTerm", "name": t.term, "description": t.short,
             "url": f"{page}#{t.slug}", "inDefinedTermSet": page}
            for t in terms
        ],
    })
    ctx = {
        "groups": sorted(groups.items()),
        "letters": letters,
        "term_count": len(terms),
        "schema": schema,
    }
    return render(request, "content/glossary.html", ctx)


# ---------------------------------------------------------------- learning paths (CT-05)

STEP_KINDS = [
    ("/workshops/", "Workshop", "fa-solid fa-person-chalkboard"),
    ("/productinfo/", "Project", "fa-solid fa-microchip"),
    ("/tools/", "Calculator", "fa-solid fa-sliders"),
    ("/glossary/", "Glossary", "fa-solid fa-lightbulb"),
    ("/guides/", "Guide", "fa-solid fa-file-lines"),
]


def _step_kind(url: str):
    for prefix, label, icon in STEP_KINDS:
        if url.startswith(prefix):
            return label, icon
    return "Step", "fa-solid fa-arrow-right"


def learning_path_list(request):
    paths = list(LearningPath.objects.filter(is_published=True))
    for p in paths:
        p.step_count = len(p.step_list)
    return render(request, "content/learning_path_list.html", {"paths": paths})


def learning_path_detail(request, slug):
    path = get_object_or_404(LearningPath, slug=slug, is_published=True)
    steps = path.step_list
    for s in steps:
        s["kind"], s["icon"] = _step_kind(s["url"])
    schema = _json_ld({
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": path.title,
        "description": path.intro,
        "itemListOrder": "https://schema.org/ItemListOrderAscending",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": s["title"],
             **({"url": _abs(request, s["url"])} if s["url"] else {})}
            for i, s in enumerate(steps, start=1)
        ],
    })
    others = LearningPath.objects.filter(is_published=True).exclude(pk=path.pk)
    return render(request, "content/learning_path_detail.html",
                  {"path": path, "steps": steps, "others": others, "schema": schema})


# ---------------------------------------------------------------- calculators (CT-04)

COLOURS = ["black", "brown", "red", "orange", "yellow", "green", "blue", "violet", "grey", "white"]
MULTIPLIERS = {c: 10 ** i for i, c in enumerate(COLOURS)}
MULTIPLIERS.update({"gold": 0.1, "silver": 0.01})
TOLERANCES = {"brown": 1, "red": 2, "green": 0.5, "blue": 0.25, "violet": 0.1, "grey": 0.05, "gold": 5, "silver": 10}
SWATCH = {
    "black": "#111827", "brown": "#7c4a1e", "red": "#dc2626", "orange": "#f97316", "yellow": "#facc15",
    "green": "#16a34a", "blue": "#2563eb", "violet": "#7c3aed", "grey": "#9ca3af", "white": "#f8fafc",
    "gold": "#c9a227", "silver": "#c0c0c0",
}
E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]


def _trim(x: float) -> str:
    return f"{x:.3f}".rstrip("0").rstrip(".")


def format_ohms(value: float) -> str:
    for size, prefix in ((1e9, "G"), (1e6, "M"), (1e3, "k")):
        if value >= size:
            return f"{_trim(value / size)} {prefix}Ω"
    return f"{_trim(value)} Ω"


def resistor_value(bands: list[str]) -> dict:
    """4 bands: digit, digit, multiplier, tolerance. 5 bands: three digits first."""
    if len(bands) not in (4, 5):
        raise ValueError("Use 4 or 5 bands.")
    *digits, mult, tol = bands
    if any(d not in COLOURS for d in digits) or mult not in MULTIPLIERS or tol not in TOLERANCES:
        raise ValueError("Unknown colour.")
    base = int("".join(str(COLOURS.index(d)) for d in digits))
    ohms = round(base * MULTIPLIERS[mult], 6)
    pct = TOLERANCES[tol]
    return {
        "ohms": ohms,
        "label": format_ohms(ohms),
        "tolerance": pct,
        "min_label": format_ohms(round(ohms * (1 - pct / 100), 6)),
        "max_label": format_ohms(round(ohms * (1 + pct / 100), 6)),
    }


def next_e12(value: float) -> float:
    """Smallest standard E12 resistor value ≥ value (safe choice for current limiting)."""
    for decade in range(0, 8):
        for m in E12:
            v = round(m * 10 ** decade, 6)
            if v >= value - 1e-9:
                return v
    return value


def _power_rating(watts: float) -> str:
    for rating, label in ((0.125, "1/8 W"), (0.25, "1/4 W"), (0.5, "1/2 W"), (1, "1 W"), (2, "2 W"), (5, "5 W")):
        if watts * 2 <= rating:  # keep a 2× safety margin
            return label
    return "more than 5 W — reduce the current or use several LEDs per resistor"


def led_resistor(supply: float, forward: float, current_ma: float, count: int = 1) -> dict:
    drop = supply - forward * count
    if current_ma <= 0:
        raise ValueError("Current must be more than 0 mA.")
    if drop <= 0:
        raise ValueError("The supply voltage must be higher than the total LED forward voltage.")
    amps = current_ma / 1000
    r = drop / amps
    std = next_e12(r)
    watts = drop * amps
    return {
        "ohms": round(r, 2),
        "label": format_ohms(r),
        "standard": std,
        "standard_label": format_ohms(std),
        "actual_ma": round(drop / std * 1000, 2),
        "watts": round(watts, 4),
        "rating": _power_rating(watts),
    }


def voltage_divider(vin: float, r1_k: float, r2_k: float) -> dict:
    if r1_k <= 0 or r2_k <= 0:
        raise ValueError("Both resistors must be more than 0.")
    total = r1_k + r2_k
    vout = vin * r2_k / total
    ma = vin / total  # volts / kΩ = mA
    return {"vout": round(vout, 4), "ratio": round(r2_k / total, 4), "ma": round(ma, 4), "mw": round(vin * ma, 4)}


def battery_life(capacity_mah: float, load_ma: float, usable_pct: float = 80) -> dict:
    if load_ma <= 0:
        raise ValueError("Load current must be more than 0 mA.")
    if not 0 < usable_pct <= 100:
        raise ValueError("Usable capacity must be between 1 and 100 %.")
    hours = capacity_mah * usable_pct / 100 / load_ma
    days, rem = divmod(hours, 24)
    return {"hours": round(hours, 2), "days": int(days), "rem_hours": round(rem, 1)}


CALCULATORS = [
    {"slug": "resistor-colour-code", "title": "Resistor colour code calculator",
     "summary": "Read a resistor's value and tolerance from its 4 or 5 colour bands.",
     "icon": "fa-solid fa-gauge-high", "terms": ["resistor-colour-code", "ohms-law", "multimeter", "breadboard"]},
    {"slug": "led-resistor", "title": "LED resistor calculator",
     "summary": "Find the right current-limiting resistor for one or more LEDs in series.",
     "icon": "fa-solid fa-lightbulb", "terms": ["led", "ohms-law", "gpio", "pwm"]},
    {"slug": "voltage-divider", "title": "Voltage divider calculator",
     "summary": "Work out the output voltage of two resistors — for scaling a sensor or battery into an ADC.",
     "icon": "fa-solid fa-diagram-project", "terms": ["voltage-divider", "adc", "esp32", "ohms-law"]},
    {"slug": "battery-life", "title": "Battery life calculator",
     "summary": "Estimate how many hours a battery will run your project from its mAh rating and load current.",
     "icon": "fa-solid fa-bolt", "terms": ["mah", "bms", "esp32", "solar-charge-controller"]},
]
CALC_BY_SLUG = {c["slug"]: c for c in CALCULATORS}


def _num(params, key, default, lo=None, hi=None, label=""):
    """Read a finite float GET param; fall back to default when blank/invalid."""
    raw = str(params.get(key, "")).strip()
    label = label or key
    try:
        v = float(raw) if raw else float(default)
    except ValueError:
        return float(default), f"{label}: “{raw[:20]}” is not a number."
    if not math.isfinite(v) or (lo is not None and v < lo) or (hi is not None and v > hi):
        return float(default), f"{label} must be between {_trim(lo)} and {_trim(hi)}."
    return v, ""


def _run(out: dict, fn, *args) -> dict:
    """Fill out['result'] unless an input was invalid; turn maths errors into messages."""
    if not out["error"]:
        try:
            out["result"] = fn(*args)
        except ValueError as exc:
            out["error"] = str(exc)
    # Plain number strings (no trailing zeros), matching what the live JS shows.
    out["shown"] = {k: (f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else v)
                    for k, v in out.get("result", {}).items()}
    return out


def _calc_resistor(params) -> dict:
    bands = 5 if params.get("bands") == "5" else 4
    pick = lambda key, default, allowed: params.get(key) if params.get(key) in allowed else default  # noqa: E731
    d1 = pick("d1", "yellow", COLOURS)
    d2 = pick("d2", "violet", COLOURS)
    d3 = pick("d3", "black", COLOURS)
    mult = pick("m", "red", list(MULTIPLIERS))
    tol = pick("t", "gold", list(TOLERANCES))
    chosen = [d1, d2] + ([d3] if bands == 5 else []) + [mult, tol]
    return {
        "inputs": {"bands": bands, "d1": d1, "d2": d2, "d3": d3, "m": mult, "t": tol},
        "result": resistor_value(chosen),
        "swatches": [SWATCH[c] for c in chosen],
        "digit_colours": COLOURS,
        "mult_colours": list(MULTIPLIERS),
        "tol_colours": list(TOLERANCES),
        "tolerances": TOLERANCES,
    }


def _calc_led(params) -> dict:
    vs, e1 = _num(params, "vs", 5, 0, 1000, "Supply voltage")
    vf, e2 = _num(params, "vf", 2, 0, 50, "Forward voltage")
    ma, e3 = _num(params, "ma", 15, 0, 5000, "LED current")
    n, e4 = _num(params, "n", 1, 1, 100, "Number of LEDs")
    out = {"inputs": {"vs": _trim(vs), "vf": _trim(vf), "ma": _trim(ma), "n": int(n)},
           "error": e1 or e2 or e3 or e4}
    return _run(out, led_resistor, vs, vf, ma, int(n))


def _calc_divider(params) -> dict:
    vin, e1 = _num(params, "vin", 12, 0, 100000, "Input voltage")
    r1, e2 = _num(params, "r1", 30, 0, 1e7, "R1")
    r2, e3 = _num(params, "r2", 10, 0, 1e7, "R2")
    out = {"inputs": {"vin": _trim(vin), "r1": _trim(r1), "r2": _trim(r2)}, "error": e1 or e2 or e3}
    return _run(out, voltage_divider, vin, r1, r2)


def _calc_battery(params) -> dict:
    cap, e1 = _num(params, "cap", 2000, 0, 1e7, "Capacity")
    load, e2 = _num(params, "load", 100, 0, 1e6, "Load current")
    usable, e3 = _num(params, "usable", 80, 1, 100, "Usable capacity")
    out = {"inputs": {"cap": _trim(cap), "load": _trim(load), "usable": _trim(usable)}, "error": e1 or e2 or e3}
    return _run(out, battery_life, cap, load, usable)


CALC_FUNCS = {
    "resistor-colour-code": _calc_resistor,
    "led-resistor": _calc_led,
    "voltage-divider": _calc_divider,
    "battery-life": _calc_battery,
}


def calculator_list(request):
    return render(request, "content/calculator_list.html", {"calculators": CALCULATORS})


def calculator_detail(request, slug):
    calc = CALC_BY_SLUG.get(slug)
    if calc is None:
        raise Http404("No such calculator")
    data = CALC_FUNCS[slug](request.GET)
    found = {t.slug: t for t in GlossaryTerm.objects.filter(slug__in=calc["terms"])}
    terms = [found[s] for s in calc["terms"] if s in found]
    url = _abs(request, request.path)
    schema = _json_ld({
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": calc["title"],
        "description": calc["summary"],
        "url": url,
        "applicationCategory": "EducationalApplication",
        "operatingSystem": "Any (web browser)",
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
    })
    ctx = {
        "calc": calc,
        "data": data,
        "terms": terms,
        "others": [c for c in CALCULATORS if c["slug"] != slug],
        "schema": schema,
        "form_template": f"content/calc/_{slug.replace('-', '_')}.html",
        "script": f"mainapp/js/calc-{slug}.js",
    }
    return render(request, "content/calculator_detail.html", ctx)


# ---------------------------------------------------------------- report templates (CT-02)

TEMPLATE_FILES = [
    {
        "file": "project-report-template.docx",
        "title": "Project report template (Word, .docx)",
        "icon": "fa-solid fa-file-lines",
        "contents": [
            "Cover page and certificate", "Acknowledgement and abstract", "Table of contents",
            "Chapters 1–7 with guidance text in every section", "References (IEEE style) and appendix",
        ],
    },
    {
        "file": "project-presentation-template.pptx",
        "title": "Project presentation template (PowerPoint, .pptx)",
        "icon": "fa-solid fa-person-chalkboard",
        "contents": [
            "Title, problem statement and objectives", "Block diagram and components", "Working and results",
            "Applications and future scope", "References and thank-you slide",
        ],
    },
]


def report_templates(request):
    files = []
    for f in TEMPLATE_FILES:
        path = DOWNLOADS_DIR / f["file"]
        size = path.stat().st_size if path.exists() else 0
        files.append({**f, "url": static(f"mainapp/downloads/{f['file']}"),
                      "size_kb": max(1, round(size / 1024)) if size else 0, "exists": bool(size)})
    return render(request, "content/report_templates.html", {"files": files})


# ---------------------------------------------------------------- challenges (CT-07)

def challenges(request):
    contacts = whatsapp_links(
        kind="general",
        title="Monthly build challenge — my entry",
        url=_abs(request, request.path),
        extra="Name:\nClass / college and city:\nWhat I built (2–3 lines):\nPhoto or video link:",
        source="challenges",
    )
    return render(request, "content/challenges.html", {"contacts": contacts})


# ---------------------------------------------------------------- policies (PO-01/02)

def policies(request):
    s = SiteSettings.current()
    contacts = whatsapp_links(kind="general", title="Question about your policies",
                              url=_abs(request, request.path), source="policies")
    return render(request, "content/policies.html", {"s": s, "contacts": contacts})


# ---------------------------------------------------------------- llms.txt (SE-08)

LLMS_CACHE_SECONDS = 60 * 60


def _llms_body(request) -> str:
    from ..product_catalog import list_products

    a = lambda p: _abs(request, p)  # noqa: E731
    lines = [
        f"# {BRAND}",
        "",
        "> HandMadeProjects is an Indian learning platform for college and school students: step-by-step "
        "engineering and science project guides (IoT, Arduino/ESP32, AI/ML, electrical, mechanical, software), "
        "hardware kits, hands-on workshops for colleges and schools, and free learning resources. "
        "Enquiries and orders are handled over WhatsApp.",
        "",
        "Students are expected to understand and present their own work; we provide guidance and learning material.",
        "",
        "## Services",
        f"- [Project catalog]({a('/productlist/')}): all project guides and kits, filterable by category, branch and level",
        f"- [College projects]({a('/college/')}): projects by engineering branch and year",
        f"- [School projects]({a('/school/')}): science models and beginner coding projects by class",
        f"- [Collections]({a('/collections/')}): curated shortlists of projects",
        f"- [Model Craft]({a('/model-craft/')}): concept renders of paper and cardboard models (inspiration, not real student builds)",
        f"- [Electronic components]({a('/accessories/')}): modules and parts",
        f"- [AI content services]({a('/aicontent/')})",
        f"- [Internships]({a('/internship/')})",
        f"- [Contact]({a('/contactus/')})",
        "",
        "## Workshops",
        f"- [All workshops]({a('/workshops/')}): 40–60 minute hands-on sessions for colleges and schools",
    ]
    for w in Workshop.objects.filter(is_published=True).order_by("title"):
        lines.append(f"- [{w.title}]({a(w.get_absolute_url())})")
    lines += ["", "## Guides", f"- [All guides]({a('/guides/')})"]
    for g in Guide.objects.filter(is_published=True):
        lines.append(f"- [{g.title}]({a(g.get_absolute_url())}): {g.summary}")
    lines += ["", "## Learning resources",
              f"- [Glossary]({a('/glossary/')}): one-line explanations of electronics, IoT and AI terms",
              f"- [Learning paths]({a('/learning-paths/')}): ordered steps across workshops and projects"]
    for p in LearningPath.objects.filter(is_published=True):
        lines.append(f"- [{p.title}]({a(p.get_absolute_url())})")
    lines.append(f"- [Report and PPT templates]({a('/project-report-templates/')}): free DOCX and PPTX downloads")
    lines.append(f"- [Monthly build challenge]({a('/challenges/')})")
    lines += ["", "## Tools", f"- [All calculators]({a('/tools/')})"]
    for c in CALCULATORS:
        lines.append(f"- [{c['title']}]({a('/tools/' + c['slug'] + '/')}): {c['summary']}")
    lines += ["", "## Policies",
              f"- [Refunds, delivery, support and workshop policies]({a('/policies/')})",
              f"- [Privacy policy]({a('/privacy-policy/')})",
              f"- [Terms of service]({a('/terms-of-service/')})",
              "", "## Projects (Markdown versions)"]
    for p in list_products():
        title = " ".join(str(p.productname or "").split()).replace("[", "(").replace("]", ")") or f"Project {p.prodid}"
        lines.append(f"- [{title}]({a(f'/md/{p.category_slug}/{p.prodid}/')}): {p.category_slug} project")
    return "\n".join(lines) + "\n"


@cache_control(public=True, max_age=LLMS_CACHE_SECONDS)
def llms_txt(request):
    key = f"llms_txt:{request.get_host()}:{request.scheme}"
    body = cache.get(key)
    if body is None:
        body = _llms_body(request)
        cache.set(key, body, LLMS_CACHE_SECONDS)
    return HttpResponse(body, content_type="text/plain; charset=utf-8")
