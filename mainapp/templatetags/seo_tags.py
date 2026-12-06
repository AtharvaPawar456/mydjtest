"""Template filters for SEO text (Task 18). See mainapp/seo_text.py."""
import re

from django import template
from django.utils.html import escape

from ..seo_text import fix_acronyms, seo_description, seo_title, smart_case

register = template.Library()


@register.filter
def smart_title(value):
    """Title case that keeps acronyms right: 'an led' -> 'an LED'."""
    return smart_case(value)


@register.filter
def acronyms(value):
    """Only fix acronym casing; leave other words as written."""
    return fix_acronyms(value)


@register.filter(name="seo_title")
def seo_title_filter(value, page=None):
    # Escaped here: {% filter %} output is not auto-escaped, and the helper
    # unescapes entities while cleaning.
    return escape(seo_title(value, page))


@register.filter(name="seo_desc")
def seo_desc_filter(value, pad=""):
    return escape(seo_description(value, pad))


def _product_pad(product) -> str:
    cat = getattr(product, "category_label", "") or "Engineering"
    # Short labels: "Class 5–7 (Middle)" -> "Class 5–7", "Engineering (BE/BTech)" -> "BE/BTech".
    levels = []
    for label in list(getattr(product, "level_labels", []) or [])[:2]:
        inner = re.search(r"\(([^)]*)\)", label)
        short = inner.group(1) if inner and label.startswith("Engineering") else re.sub(r"\s*\(.*?\)", "", label)
        levels.append(short.split(" / ")[0].strip())
    who = f" for {' & '.join(levels)} students" if levels else ""
    if getattr(product, "is_school", False):
        return f"{cat} project{who}: materials, step-by-step build, the science behind it and safety notes."
    return f"{cat} project guide{who}: components, build steps, code and report."


@register.simple_tag
def product_meta_description(product):
    """120–155 char description: the project's highlight + category/level context."""
    highlight = getattr(product, "highlighttitle", "") or ""
    if highlight.strip() in ("", "*"):
        highlight = smart_case(getattr(product, "productname", ""))
    return seo_description(highlight, _product_pad(product))


def _short_level(label: str) -> str:
    inner = re.search(r"\(([^)]*)\)", label)
    if inner and label.startswith("Engineering"):
        return inner.group(1)
    return re.sub(r"\s*\(.*?\)", "", label).split(" / ")[0].strip()


@register.simple_tag(takes_context=True)
def listing_seo(context):
    """
    Distinct <title>/description for /productlist/ variants (category, search,
    audience filters). Returns {"title": ..., "description": ...}; pagination
    ("– Page N") is added by the base template's seo_title filter.
    """
    from ..audience_data import label_for

    q = (context.get("searchQuery") or "").strip()
    cat = (context.get("category_display_name") or "").strip()
    f = context.get("audience_filter")
    count = context.get("productListcount")

    who_bits = []
    aud = getattr(f, "aud", "") if f else ""
    if f:
        who_bits += [_short_level(label_for(s)) for s in getattr(f, "levels", [])[:2]]
        who_bits += [label_for(s).split(" (")[0] for s in getattr(f, "branches", [])[:2]]
        who_bits += [label_for(s) for s in getattr(f, "ptypes", [])[:2]]
        who_bits += [s.title() for s in getattr(f, "difficulties", [])[:1]]

    if q:
        head = f"“{q}” Projects"
    elif cat:
        head = f"{cat} Projects"
    else:
        head = "Engineering & School Projects"
    if who_bits:
        head = f"{' · '.join(who_bits)} {head}" if not q else f"{head} – {' · '.join(who_bits)}"
    if aud == "college" and not cat and not q:
        head = head.replace("Engineering & School Projects", "College Engineering Projects")
    elif aud == "school" and not cat and not q:
        head = head.replace("Engineering & School Projects", "School Projects")

    n = f"{count} " if isinstance(count, int) and count else ""
    if q:
        desc = f"{n}project guides matching “{q}” on HandMadeProjects — with components, circuit diagrams, code and step-by-step build instructions."
    elif cat:
        desc = f"Browse {n}{cat.lower()} project guides for students — components, build steps, code and reports, filterable by level and branch."
    elif who_bits:
        who = " · ".join(who_bits)
        aud_word = {"college": "college", "school": "school"}.get(aud, "student")
        desc = f"Browse {n}{who} {aud_word} project guides on HandMadeProjects — components, build steps, code and reports for every project."
    else:
        desc = f"Browse {n}engineering and school project guides — filter by college level, branch, class band and difficulty, with step-by-step builds."
    return {"title": smart_case_keep(head), "description": desc}


def smart_case_keep(text: str) -> str:
    """Fix acronyms only (labels are already cased)."""
    return fix_acronyms(text)


_H1_TAG = re.compile(r"<(/?)h1(\s[^>]*)?>", re.IGNORECASE)


@register.filter
def demote_h1(html):
    """Stored description HTML must not add extra <h1>s (the page title is the
    only H1): turn <h1 …>…</h1> into <h2 …>…</h2>. Applied before |safe."""
    if not html:
        return html
    return _H1_TAG.sub(lambda m: f"<{m.group(1)}h2{m.group(2) or ''}>", str(html))
