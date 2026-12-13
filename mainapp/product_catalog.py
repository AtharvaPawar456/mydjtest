"""
Catalog helpers for the seven per-category project models.

Use this instead of querying a single mixed ProductInfo table.
"""
from __future__ import annotations

from django.db.models import Q
from django.shortcuts import get_object_or_404

from .models import (
    Project_Craft,
    Project_Electrical,
    Project_Hardware,
    Project_Mechanical,
    Project_Science,
    Project_Simulation,
    Project_Software,
)
from .product_categories_data import canonical_slug

# slug → concrete model
CATEGORY_PRODUCT_MODELS = {
    Project_Software.category_slug: Project_Software,
    Project_Hardware.category_slug: Project_Hardware,
    Project_Electrical.category_slug: Project_Electrical,
    Project_Mechanical.category_slug: Project_Mechanical,
    Project_Simulation.category_slug: Project_Simulation,
    Project_Science.category_slug: Project_Science,
    Project_Craft.category_slug: Project_Craft,
}

ALL_PRODUCT_MODELS = list(CATEGORY_PRODUCT_MODELS.values())

PRODUCT_FIELD_NAMES = (
    "prodid",
    "productname",
    "mainimgbasetxt",
    "prodtags",
    "prodcost",
    "highlighttitle",
    "prodinfo",
    "gallery",
    "ytlinks",
    "components",
    "documents",
    "timestamp",
)


def get_product_model(slug: str):
    """Return the product model class for a category slug (or legacy alias)."""
    key = canonical_slug(slug)
    return CATEGORY_PRODUCT_MODELS.get(key)


def get_product(category_slug: str, prod_id: int):
    Model = get_product_model(category_slug)
    if Model is None:
        return None
    return Model.objects.filter(prodid=prod_id).first()


def get_product_or_404(category_slug: str, prod_id: int):
    Model = get_product_model(category_slug)
    if Model is None:
        from django.http import Http404

        raise Http404("Unknown product category")
    return get_object_or_404(Model, prodid=prod_id)


def find_product_by_id(prod_id: int):
    """
    Locate a product by primary key across all category tables.
    Safe because IDs were migrated from a single shared ProductInfo sequence
    (at most one table holds a given prodid).
    """
    for Model in ALL_PRODUCT_MODELS:
        obj = Model.objects.filter(prodid=prod_id).first()
        if obj is not None:
            return obj
    return None


def search_filter_q(search_query: str) -> Q:
    return (
        Q(productname__icontains=search_query)
        | Q(prodtags__icontains=search_query)
        | Q(highlighttitle__icontains=search_query)
        | Q(prodinfo__icontains=search_query)
    )


# Large text columns the catalog cards never render. prodinfo alone is ~1 MB
# across the catalog; loading it for every card made /productlist/ slow.
LISTING_DEFERRED_FIELDS = ("prodinfo", "gallery", "components", "documents", "ytlinks")


def list_products(*, category_slug: str | None = None, search_query: str = ""):
    """
    Return a list of product instances sorted by timestamp desc.
    Suitable for catalogs of this site's size; paginate in the view.
    """
    home = None
    if category_slug:
        home = get_product_model(category_slug)
        # Own table plus projects from other tables cross-listed into this category.
        models = ALL_PRODUCT_MODELS if home is not None else []
    else:
        models = ALL_PRODUCT_MODELS

    items = []
    for Model in models:
        qs = Model.objects.defer(*LISTING_DEFERRED_FIELDS)
        if home is not None and Model is not home:
            qs = qs.filter(also_in_categories__icontains=home.category_slug)
        if search_query:
            qs = qs.filter(search_filter_q(search_query))
        items.extend(list(qs))
    items.sort(key=lambda p: p.timestamp or p.prodid, reverse=True)
    return items


def count_products(*, category_slug: str | None = None) -> int:
    if category_slug:
        home = get_product_model(category_slug)
        if home is None:
            return 0
        extra = sum(
            M.objects.filter(also_in_categories__icontains=home.category_slug).count()
            for M in ALL_PRODUCT_MODELS
            if M is not home
        )
        return home.objects.count() + extra
    return sum(M.objects.count() for M in ALL_PRODUCT_MODELS)


def product_row_dict(obj) -> dict:
    """Serialize a product instance to a plain dict (for migrations / seeds)."""
    return {name: getattr(obj, name) for name in PRODUCT_FIELD_NAMES}


# ---------------------------------------------------------------- Task 22: sort, refs, collections, related

SORTS = [
    ("new", "Newest"),
    ("easy", "Easiest first"),
    ("price", "Price: low to high"),
    ("-price", "Price: high to low"),
]
SORT_LABELS = dict(SORTS)
_DIFF_RANK = {"beginner": 0, "intermediate": 1, "advanced": 2}
_QUOTE = 10 ** 9  # kit with no fixed price sorts after every priced item


def parse_sort(value) -> str:
    v = (value or "").strip()
    return v if v in SORT_LABELS else "new"


def _price_key(p) -> int:
    v = p.price_value
    if v is not None:
        return v
    return _QUOTE if getattr(p, "offering", "guide") == "kit" else 0  # free guide = 0


def _hours_key(p) -> int:
    h = p.build_hours
    return h[0] if h else 10 ** 6


def sort_products(products, sort: str) -> list:
    """Stable server-side sort (PL-01). Input is assumed newest-first already."""
    items = list(products)
    if sort == "easy":
        items.sort(key=lambda p: (_DIFF_RANK.get((p.difficulty or "").lower(), 1), _hours_key(p)))
    elif sort in ("price", "-price"):
        sign = 1 if sort == "price" else -1
        # "Ask for a quote" kits have no number: always after the priced/free items.
        items.sort(key=lambda p: (_price_key(p) >= _QUOTE, sign * _price_key(p)))
    return items


def parse_refs(raw, limit: int = 20) -> list[tuple[str, int]]:
    """'hardware:12,electrical:40' -> [('hardware', 12), ('electrical', 40)] (deduped, valid only)."""
    out = []
    for part in str(raw or "").replace(";", ",").replace("\n", ",").split(","):
        cat, _, pid = part.strip().partition(":")
        key = canonical_slug(cat.strip()) if cat.strip() else ""
        if key in CATEGORY_PRODUCT_MODELS and pid.strip().isdigit():
            ref = (key, int(pid))
            if ref not in out:
                out.append(ref)
        if len(out) >= limit:
            break
    return out


def products_by_refs(refs) -> list:
    """Load products for [(category, id)] keeping the given order; missing ones dropped."""
    by_cat: dict = {}
    for cat, pid in refs:
        by_cat.setdefault(cat, []).append(pid)
    found = {}
    for cat, ids in by_cat.items():
        for obj in CATEGORY_PRODUCT_MODELS[cat].objects.filter(prodid__in=ids):
            found[(cat, obj.prodid)] = obj
    return [found[r] for r in refs if r in found]


# Collection rules (PL-07). Plain words in tag_contains are OR-matched against
# title + tags + highlight. Special tokens are AND-ed extra rules:
#   tech:<slug>  type:<slug>  scale:<mini|major>  hours<=<N>  ptype:<slug>
def _collection_rule_tokens(text):
    words, special = [], []
    for tok in (t.strip().lower() for t in (text or "").split(",")):
        if not tok:
            continue
        if tok.startswith(("tech:", "type:", "scale:", "ptype:")) or tok.startswith("hours<="):
            special.append(tok)
        else:
            words.append(tok)
    return words, special


def _matches_special(p, tok) -> bool:
    if tok.startswith("hours<="):
        try:
            limit = int(tok[7:])
        except ValueError:
            return True
        h = p.build_hours
        return bool(h) and h[1] <= limit
    key, _, val = tok.partition(":")
    if key == "tech":
        return val in p.technology_list
    if key == "type":
        return p.build_type_value == val
    if key == "scale":
        return p.scale_value == val
    if key == "ptype":
        return val in p.project_type_list
    return True


def collection_matches(c, p) -> bool:
    import re
    from .menu_card import haystack

    if c.category and not (p.category_slug == c.category or c.category in p.also_in_slugs):
        return False
    if c.audience and c.audience not in p.audience_list:
        return False
    if c.level and c.level not in p.level_list:
        return False
    if c.branch and c.branch not in p.branch_list:
        return False
    if c.difficulty and (p.difficulty or "").lower() != c.difficulty.lower():
        return False
    if c.max_price is not None:
        v = p.price_value
        if v is None or v > c.max_price:
            return False
    words, special = _collection_rule_tokens(c.tag_contains)
    if words:
        text = haystack(p)
        if not any(re.search(r"\b" + re.escape(w) + r"\b", text, re.I) for w in words):
            return False
    return all(_matches_special(p, t) for t in special)


def _has_rules(c) -> bool:
    return bool(c.category or c.audience or c.level or c.branch or c.difficulty
                or c.max_price is not None or (c.tag_contains or "").strip())


def collection_products(c, products=None) -> list:
    """Explicit picks first, then rule matches (newest first), capped at c.limit (0 = all)."""
    picks = products_by_refs(parse_refs(c.items, limit=100))
    seen = {p.ref for p in picks}
    out = list(picks)
    if _has_rules(c):
        pool = products if products is not None else list_products()
        out += [p for p in pool if p.ref not in seen and collection_matches(c, p)]
    return out[: c.limit] if c.limit else out


def related_products(product, pool=None, n: int = 6) -> list:
    """PD-10: same category + audience first, then shared technology / tags / branch."""
    pool = pool if pool is not None else list_products()
    me_tech = set(product.technology_list)
    me_tags = {t.strip().lower() for t in (product.prodtags or "").split(",") if t.strip() and t.strip() != "*"}
    me_aud, me_br = set(product.audience_list), set(product.branch_list)
    scored = []
    for p in pool:
        if p.ref == product.ref:
            continue
        same_cat = p.category_slug == product.category_slug or product.category_slug in p.also_in_slugs
        same_aud = bool(me_aud & set(p.audience_list))
        tags = {t.strip().lower() for t in (p.prodtags or "").split(",") if t.strip()}
        score = (4 if same_cat and same_aud else 0) + 2 * len(me_tech & set(p.technology_list)) \
            + len(me_tags & tags) + len(me_br & set(p.branch_list)) * 0.5 + (1 if same_aud else 0)
        if score > 1:
            scored.append((score, p))
    scored.sort(key=lambda sp: -sp[0])  # stable: newest first among equals
    return [p for _, p in scored[:n]]
