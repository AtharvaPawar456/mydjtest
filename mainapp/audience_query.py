"""
College / School audience filtering (Task 16).

Public API (contract in ai-space/tasks/task-16.md — the templates and
audience-filter.js depend on these names):

    AudienceFilter                       parsed filter state
    parse_audience_params(querydict)     -> AudienceFilter
    apply_audience_filter(products, f)   -> list
    audience_facets(products, f, request)-> {"aud": [...], "level": [...], "branch": [...],
                                             "ptype": [...], "difficulty": [...]}
        each item: {slug, label, icon, count, active, url}
    active_filter_chips(f, request)      -> [{label, remove_url}]
    clear_filters_url(request)           -> str
    segment_summary()                    -> dict (cached 10 min) for the homepage bento / hubs

Semantics: values OR within a group, AND across groups. Facet counts are
computed with every *other* active group applied (standard faceted search), so a
chip shows how many results you'd get by adding it.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from django.core.cache import cache
from django.http import QueryDict

from .audience_data import (
    AUDIENCES,
    BRANCHES,
    BRANCH_SLUGS,
    COLLEGE_LEVELS,
    LEVEL_SLUGS,
    PROJECT_TYPE_SLUGS,
    SCHOOL_LEVELS,
    SCHOOL_PROJECT_TYPES,
    AUDIENCE_SLUGS,
    label_for,
)

DIFFICULTIES = [
    {"slug": "beginner", "label": "Beginner", "icon": "fa-solid fa-seedling"},
    {"slug": "intermediate", "label": "Intermediate", "icon": "fa-solid fa-signal"},
    {"slug": "advanced", "label": "Advanced", "icon": "fa-solid fa-rocket"},
]
DIFFICULTY_SLUGS = {d["slug"] for d in DIFFICULTIES}

# Param names (keep in sync with audience-filter.js)
P_AUD, P_LEVEL, P_BRANCH, P_PTYPE, P_DIFF, P_MAXCOST = (
    "aud", "level", "branch", "ptype", "difficulty", "maxcost",
)
# Task 22 catalog filters (PL-03/04/05, AU-06): project type, technology, kit/guide, mini/major.
P_TYPE, P_TECH, P_OFFERING, P_SCALE = "type", "tech", "offering", "scale"
CATALOG_PARAMS = (P_TYPE, P_TECH, P_OFFERING, P_SCALE)
FILTER_PARAMS = (P_AUD, P_LEVEL, P_BRANCH, P_PTYPE, P_DIFF, P_MAXCOST) + CATALOG_PARAMS
OFFERINGS = [
    {"slug": "kit", "label": "Kit + guide", "icon": "fa-solid fa-box-open"},
    {"slug": "guide", "label": "Guide only", "icon": "fa-solid fa-book-open"},
]
BUILD_TYPES = [
    {"slug": "hardware", "label": "Hardware", "icon": "fa-solid fa-microchip"},
    {"slug": "software", "label": "Software", "icon": "fa-solid fa-code"},
    {"slug": "hybrid", "label": "Hybrid", "icon": "fa-solid fa-layer-group"},
    {"slug": "simulation", "label": "Simulation", "icon": "fa-solid fa-wave-square"},
]
SCALES = [
    {"slug": "mini", "label": "Mini project", "icon": ""},
    {"slug": "major", "label": "Major project", "icon": ""},
]


def _tech_items():
    from .menu_card import TECHNOLOGIES
    return [{"slug": s, "label": l, "icon": ""} for s, l, _ in TECHNOLOGIES]

SEGMENT_CACHE_KEY = "audience_segment_summary_v2"
SEGMENT_CACHE_SECONDS = 600
SEGMENT_THUMBS = 6
SEGMENT_SLIDES = 8  # homepage card rotation (Task 24)


@dataclass
class AudienceFilter:
    aud: str = ""
    levels: list = field(default_factory=list)
    branches: list = field(default_factory=list)
    ptypes: list = field(default_factory=list)
    difficulties: list = field(default_factory=list)
    maxcost: int | None = None
    types: list = field(default_factory=list)
    techs: list = field(default_factory=list)
    offering: str = ""
    scale: str = ""

    @property
    def is_active(self) -> bool:
        return bool(self.aud or self.levels or self.branches or self.ptypes
                    or self.difficulties or self.maxcost is not None
                    or self.types or self.techs or self.offering or self.scale)

    def without(self, group: str) -> "AudienceFilter":
        """Copy with one group cleared (for facet counts)."""
        f = AudienceFilter(self.aud, list(self.levels), list(self.branches),
                           list(self.ptypes), list(self.difficulties), self.maxcost,
                           list(self.types), list(self.techs), self.offering, self.scale)
        if group == P_AUD:
            f.aud = ""
        elif group == P_LEVEL:
            f.levels = []
        elif group == P_BRANCH:
            f.branches = []
        elif group == P_PTYPE:
            f.ptypes = []
        elif group == P_DIFF:
            f.difficulties = []
        elif group == P_MAXCOST:
            f.maxcost = None
        elif group == P_TYPE:
            f.types = []
        elif group == P_TECH:
            f.techs = []
        elif group == P_OFFERING:
            f.offering = ""
        elif group == P_SCALE:
            f.scale = ""
        return f


# ---------------------------------------------------------------- parsing

def _multi(querydict, name, allowed) -> list:
    """Repeatable param; also accepts comma-separated values. Unknown slugs dropped."""
    out = []
    for raw in querydict.getlist(name) if hasattr(querydict, "getlist") else [querydict.get(name, "")]:
        for part in (raw or "").split(","):
            s = part.strip().lower()
            if s in allowed and s not in out:
                out.append(s)
    return out


def parse_audience_params(querydict) -> AudienceFilter:
    if querydict is None:
        querydict = QueryDict("")
    aud = (querydict.get(P_AUD) or "").strip().lower()
    if aud not in AUDIENCE_SLUGS:
        aud = ""
    maxcost = None
    raw_cost = (querydict.get(P_MAXCOST) or "").strip()
    if raw_cost:
        digits = re.sub(r"[^\d]", "", raw_cost)
        if digits:
            maxcost = int(digits)
    return AudienceFilter(
        aud=aud,
        levels=_multi(querydict, P_LEVEL, LEVEL_SLUGS),
        branches=_multi(querydict, P_BRANCH, BRANCH_SLUGS),
        ptypes=_multi(querydict, P_PTYPE, PROJECT_TYPE_SLUGS),
        difficulties=_multi(querydict, P_DIFF, DIFFICULTY_SLUGS),
        maxcost=maxcost,
        types=_multi(querydict, P_TYPE, {t["slug"] for t in BUILD_TYPES}),
        techs=_multi(querydict, P_TECH, {t["slug"] for t in _tech_items()}),
        offering=_single(querydict, P_OFFERING, {o["slug"] for o in OFFERINGS}),
        scale=_single(querydict, P_SCALE, {s["slug"] for s in SCALES}),
    )


def _single(querydict, name, allowed) -> str:
    v = (querydict.get(name) or "").strip().lower()
    return v if v in allowed else ""


# ---------------------------------------------------------------- filtering

def parse_cost(value) -> int | None:
    """'₹1,500' / '1500 INR' / '1500-2000' -> 1500 (first number); None if no digits."""
    m = re.search(r"\d[\d,]*", str(value or ""))
    if not m:
        return None
    try:
        return int(m.group(0).replace(",", ""))
    except ValueError:
        return None


def _difficulty(p) -> str:
    return (getattr(p, "difficulty", "") or "").lower()


def matches(p, f: AudienceFilter) -> bool:
    if f.aud and f.aud not in p.audience_list:
        return False
    if f.levels and not set(f.levels) & set(p.level_list):
        return False
    if f.branches and not set(f.branches) & set(p.branch_list):
        return False
    if f.ptypes and not set(f.ptypes) & set(p.project_type_list):
        return False
    if f.difficulties and _difficulty(p) not in f.difficulties:
        return False
    if f.maxcost is not None:
        cost = parse_cost(getattr(p, "prodcost", ""))
        if cost is None or cost > f.maxcost:
            return False
    if f.types and p.build_type_value not in f.types:
        return False
    if f.techs and not set(f.techs) & set(p.technology_list):
        return False
    if f.offering and (getattr(p, "offering", "") or "guide") != f.offering:
        return False
    if f.scale and p.scale_value != f.scale:
        return False
    return True


def apply_audience_filter(products, f: AudienceFilter) -> list:
    if not f or not f.is_active:
        return list(products)
    return [p for p in products if matches(p, f)]


# ---------------------------------------------------------------- URLs

def _qd(request) -> QueryDict:
    return request.GET.copy() if request is not None else QueryDict("", mutable=True)


def _path(request) -> str:
    return request.path if request is not None else ""


def _url(request, qd: QueryDict) -> str:
    qd.pop("page", None)
    qs = qd.urlencode()
    return f"{_path(request)}?{qs}" if qs else _path(request) or "?"


def toggle_url(request, name: str, value: str, single: bool = False) -> str:
    """URL with `value` toggled in param `name`; other params kept, page dropped."""
    qd = _qd(request)
    current = []
    for raw in qd.getlist(name):
        current.extend(s.strip().lower() for s in raw.split(",") if s.strip())
    if single:
        new = [] if value in current else [value]
    else:
        new = [v for v in current if v != value] if value in current else current + [value]
    qd.setlist(name, new)
    if name == P_AUD and new != current:
        # Switching audience drops the audience-specific groups (they don't carry over).
        for dep in (P_LEVEL, P_BRANCH, P_PTYPE):
            qd.pop(dep, None)
    return _url(request, qd)


def clear_filters_url(request) -> str:
    qd = _qd(request)
    for name in FILTER_PARAMS:
        qd.pop(name, None)
    return _url(request, qd)


# ---------------------------------------------------------------- facets

def _items_for(group):
    return {
        P_AUD: AUDIENCES,
        P_LEVEL: None,  # depends on audience
        P_BRANCH: BRANCHES,
        P_PTYPE: SCHOOL_PROJECT_TYPES,
        P_DIFF: DIFFICULTIES,
    }[group]


def _value_hits(p, group) -> list:
    if group == P_AUD:
        return p.audience_list
    if group == P_LEVEL:
        return p.level_list
    if group == P_BRANCH:
        return p.branch_list
    if group == P_PTYPE:
        return p.project_type_list
    if group == P_DIFF:
        return [_difficulty(p)]
    return []


def audience_facets(products, f: AudienceFilter, request=None) -> dict:
    products = list(products)
    active_values = {
        P_AUD: [f.aud] if f.aud else [],
        P_LEVEL: f.levels,
        P_BRANCH: f.branches,
        P_PTYPE: f.ptypes,
        P_DIFF: f.difficulties,
    }
    if f.aud == "school":
        level_items = SCHOOL_LEVELS
    elif f.aud == "college":
        level_items = COLLEGE_LEVELS
    else:
        level_items = COLLEGE_LEVELS + SCHOOL_LEVELS

    facets = {}
    for group in (P_AUD, P_LEVEL, P_BRANCH, P_PTYPE, P_DIFF):
        base = apply_audience_filter(products, f.without(group))
        counts: dict = {}
        for p in base:
            for v in set(_value_hits(p, group)):
                counts[v] = counts.get(v, 0) + 1
        items = level_items if group == P_LEVEL else _items_for(group)
        facets[group] = [
            {
                "slug": it["slug"],
                "label": it.get("short", it["label"]) if group == P_AUD else it["label"],
                "icon": it.get("icon", ""),
                "count": counts.get(it["slug"], 0),
                "active": it["slug"] in active_values[group],
                "url": toggle_url(request, group, it["slug"], single=(group == P_AUD)),
            }
            for it in items
        ]
    # Audience-specific groups are only meaningful for their audience.
    if f.aud == "school":
        facets[P_BRANCH] = []
    elif f.aud == "college":
        facets[P_PTYPE] = []
    return facets


def active_filter_chips(f: AudienceFilter, request=None) -> list:
    chips = []
    if f.aud:
        chips.append({"label": label_for(f.aud), "remove_url": toggle_url(request, P_AUD, f.aud, single=True)})
    for name, values in ((P_LEVEL, f.levels), (P_BRANCH, f.branches), (P_PTYPE, f.ptypes)):
        for v in values:
            chips.append({"label": label_for(v), "remove_url": toggle_url(request, name, v)})
    for v in f.difficulties:
        chips.append({"label": v.title(), "remove_url": toggle_url(request, P_DIFF, v)})
    if f.maxcost is not None:
        qd = _qd(request)
        qd.pop(P_MAXCOST, None)
        chips.append({"label": f"Under ₹{f.maxcost:,}", "remove_url": _url(request, qd)})
    labels = _catalog_labels()
    for v in f.types:
        chips.append({"label": labels[P_TYPE].get(v, v), "remove_url": toggle_url(request, P_TYPE, v)})
    for v in f.techs:
        chips.append({"label": labels[P_TECH].get(v, v), "remove_url": toggle_url(request, P_TECH, v)})
    if f.offering:
        chips.append({"label": labels[P_OFFERING][f.offering],
                      "remove_url": toggle_url(request, P_OFFERING, f.offering, single=True)})
    if f.scale:
        chips.append({"label": labels[P_SCALE][f.scale],
                      "remove_url": toggle_url(request, P_SCALE, f.scale, single=True)})
    return chips


def _catalog_labels() -> dict:
    return {
        P_TYPE: {t["slug"]: t["label"] for t in BUILD_TYPES},
        P_TECH: {t["slug"]: t["label"] for t in _tech_items()},
        P_OFFERING: {o["slug"]: o["label"] for o in OFFERINGS},
        P_SCALE: {s["slug"]: s["label"] for s in SCALES},
    }


def catalog_facets(products, f: AudienceFilter, request=None) -> dict:
    """Chip rows for the Task 22 catalog groups, same item shape as audience_facets.
    Counts apply every other active filter (audience groups included)."""
    products = list(products)
    groups = (
        (P_TYPE, BUILD_TYPES, f.types, lambda p: [p.build_type_value], False),
        (P_TECH, _tech_items(), f.techs, lambda p: p.technology_list, False),
        (P_OFFERING, OFFERINGS, [f.offering] if f.offering else [],
         lambda p: [getattr(p, "offering", "") or "guide"], True),
        (P_SCALE, SCALES, [f.scale] if f.scale else [], lambda p: [p.scale_value], True),
    )
    out = {}
    for name, items, active, hits, single in groups:
        counts: dict = {}
        for p in apply_audience_filter(products, f.without(name)):
            for v in set(hits(p)):
                counts[v] = counts.get(v, 0) + 1
        out[name] = [
            {"slug": it["slug"], "label": it["label"], "icon": it["icon"],
             "count": counts.get(it["slug"], 0), "active": it["slug"] in active,
             "url": toggle_url(request, name, it["slug"], single=single)}
            for it in items
        ]
    return out


def filter_context(request, products, f: AudienceFilter | None = None) -> tuple[list, dict]:
    """Filter `products` by the request's audience params; return (filtered, context)."""
    if f is None:
        f = parse_audience_params(request.GET)
    filtered = apply_audience_filter(products, f)
    ctx = {
        "audience_filter": f,
        "facets": audience_facets(products, f, request),
        "active_filters": active_filter_chips(f, request),
        "clear_filters_url": clear_filters_url(request),
        "result_count": len(filtered),
    }
    return filtered, ctx


# ---------------------------------------------------------------- homepage / hubs

def _is_placeholder(src: str) -> bool:
    s = (src or "").lower()
    return not s or s == "*" or "promoimg" in s or "placeholder" in s


def _thumb(p) -> dict:
    return {"src": p.display_image, "name": p.productname, "url": p.get_absolute_url()}


def _pick_thumbs(products, n=SEGMENT_THUMBS) -> list:
    real = [p for p in products if not _is_placeholder(p.mainimgbasetxt)]
    pool = real or [p for p in products if (p.mainimgbasetxt or "*") != "*"]
    return [_thumb(p) for p in pool[:n]]


def _pick_slides(products, n=SEGMENT_SLIDES) -> list:
    """Up to n real project photos for the rotating homepage card, taken from the
    categories in turn (round-robin) so one busy category can't fill the rotation."""
    groups: dict = {}
    for p in products:
        if _is_placeholder(p.mainimgbasetxt):
            continue
        groups.setdefault(getattr(p, "category_slug", ""), []).append(p)
    queues = [list(g) for g in groups.values()]
    picked = []
    while queues and len(picked) < n:
        for q in list(queues):
            picked.append(q.pop(0))
            if not q:
                queues.remove(q)
            if len(picked) >= n:
                break
    return [_thumb(p) for p in picked]


def _all_products() -> list:
    from .product_catalog import list_products  # local import: avoids a cycle via models
    return list_products()


def build_segment_summary(products=None) -> dict:
    products = list(products) if products is not None else _all_products()
    out = {}
    for aud in AUDIENCES:
        in_aud = [p for p in products if aud["slug"] in p.audience_list]
        levels = COLLEGE_LEVELS if aud["slug"] == "college" else SCHOOL_LEVELS
        groups = {"levels": (levels, "level_list")}
        if aud["slug"] == "college":
            groups["branches"] = (BRANCHES, "branch_list")
        else:
            groups["ptypes"] = (SCHOOL_PROJECT_TYPES, "project_type_list")
        entry = {
            "slug": aud["slug"],
            "label": aud["label"],
            "short": aud["short"],
            "icon": aud["icon"],
            "count": len(in_aud),
            "url": f"/{aud['slug']}/",
            "thumbs": _pick_thumbs(in_aud),
            "slides": _pick_slides(in_aud),
            "cover": None,  # set below: first slide, else first thumb
            # Every entry carries all three keys so templates can loop without
            # KeyErrors; the group that doesn't apply to an audience stays [].
            "levels": [],
            "branches": [],
            "ptypes": [],
        }
        for key, (items, attr) in groups.items():
            rows = []
            for it in items:
                members = [p for p in in_aud if it["slug"] in getattr(p, attr)]
                rows.append({
                    "slug": it["slug"],
                    "label": it["label"],
                    "icon": it["icon"],
                    "count": len(members),
                    "url": f"/{aud['slug']}/{it['slug']}/",
                    "thumbs": _pick_thumbs(members),
                })
            entry[key] = rows
        entry["cover"] = (entry["slides"] or entry["thumbs"] or [None])[0]
        out[aud["slug"]] = entry
    return out


def segment_summary() -> dict:
    data = cache.get(SEGMENT_CACHE_KEY)
    if data is None:
        data = build_segment_summary()
        cache.set(SEGMENT_CACHE_KEY, data, SEGMENT_CACHE_SECONDS)
    return data


def invalidate_segment_summary() -> None:
    cache.delete(SEGMENT_CACHE_KEY)


# ---------------------------------------------------------------- landing-page segments

def resolve_segment(audience: str, slug: str) -> dict | None:
    """For /college/<slug>/ and /school/<slug>/: which group a slug belongs to."""
    slug = (slug or "").lower()
    if audience == "college":
        for it in COLLEGE_LEVELS:
            if it["slug"] == slug:
                return {"group": P_LEVEL, **it}
        for it in BRANCHES:
            if it["slug"] == slug:
                return {"group": P_BRANCH, **it}
    elif audience == "school":
        for it in SCHOOL_LEVELS:
            if it["slug"] == slug:
                return {"group": P_LEVEL, **it}
        for it in SCHOOL_PROJECT_TYPES:
            if it["slug"] == slug:
                return {"group": P_PTYPE, **it}
    return None
