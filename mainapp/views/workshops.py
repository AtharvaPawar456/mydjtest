"""Workshops (Task 17): /workshops/ listing and /workshops/<slug>/ detail."""
import json
from urllib.parse import quote, urlencode

from django.conf import settings
from django.http import Http404
from django.shortcuts import render
from django.templatetags.static import static
from django.utils.safestring import mark_safe

from ..audience_data import AUDIENCES, label_for
from ..models import Workshop, WorkshopProgram, WorkshopSession
from ..product_catalog import ALL_PRODUCT_MODELS
from ._sections import abs_url, public_base, wa_cta

# Topic groups shown as filter chips (topic_tags are too granular to show raw).
TOPIC_GROUPS = [
    {"slug": "ai", "label": "AI & ML", "icon": "fa-solid fa-brain",
     "tags": {"agentic-ai", "llm", "genai", "rag", "local-ai", "computer-vision", "tinyml", "edge-ai",
              "prompt-engineering", "artificial-intelligence", "machine-learning", "deep-learning",
              "embeddings", "vector-database", "ollama", "yolo", "opencv"}},
    {"slug": "iot", "label": "IoT & Embedded", "icon": "fa-solid fa-microchip",
     "tags": {"iot", "esp32", "embedded", "arduino", "microcontroller", "home-automation", "mqtt",
              "raspberry-pi", "protocols"}},
    {"slug": "electronics", "label": "Electronics & PCB", "icon": "fa-solid fa-bolt",
     "tags": {"pcb", "kicad", "circuits", "electronics", "soldering", "electronics-design", "relays"}},
    {"slug": "robotics", "label": "Robotics", "icon": "fa-solid fa-robot",
     "tags": {"robotics", "motors", "pid"}},
    {"slug": "power", "label": "Power & Energy", "icon": "fa-solid fa-solar-panel",
     "tags": {"power-electronics", "solar", "ev", "mppt", "bms", "battery", "renewable"}},
    {"slug": "software", "label": "Software & Dev", "icon": "fa-solid fa-code",
     "tags": {"web-development", "django", "git", "github", "full-stack", "coding", "block-coding",
              "deployment", "portfolio"}},
    {"slug": "science", "label": "Science & STEM", "icon": "fa-solid fa-flask",
     "tags": {"science", "stem", "working-model", "exhibition", "hydraulics", "magnetism"}},
]
TOPIC_BY_SLUG = {t["slug"]: t for t in TOPIC_GROUPS}

# Duration filter (?length=…). Every workshop is a short 40–60 min session.
LENGTHS = [
    {"slug": "up-to-45", "label": "Up to 45 min", "min": 0, "max": 45},
    {"slug": "50-60", "label": "50–60 min", "min": 46, "max": 60},
]
LENGTH_BY_SLUG = {x["slug"]: x for x in LENGTHS}

SITE = "HandMadeProjects"
TITLE_MAX = 60
DESC_MIN, DESC_MAX = 120, 155
_BOUNDARY_WORDS = {"and", "with", "for", "on", "in", "of", "to", "the", "a", "an", "from", "—", "–", "-", "&"}


# ---------------------------------------------------------------- helpers

def workshop_topics(w: Workshop) -> list:
    tags = set(w.topic_tags or [])
    return [t["slug"] for t in TOPIC_GROUPS if tags & t["tags"]]


def primary_topic(w: Workshop) -> dict:
    slugs = workshop_topics(w)
    return TOPIC_BY_SLUG[slugs[0]] if slugs else TOPIC_GROUPS[-1]


def length_slug(w: Workshop) -> str:
    m = int(w.duration_minutes or 0)
    for x in LENGTHS:
        if x["min"] <= m <= x["max"]:
            return x["slug"]
    return ""


def _trim_words(text: str, limit: int) -> str:
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit + 1].rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:-–—&")


def seo_title(title: str) -> str:
    """'<Workshop title> Workshop | HandMadeProjects', <= 60 chars, trimmed at words."""
    title = " ".join((title or "").split())
    suffix_word = "" if "workshop" in title.lower() else " Workshop"
    tail = f"{suffix_word} | {SITE}"
    full = f"{title}{tail}"
    if len(full) <= TITLE_MAX:
        return full
    # Prefer the part before a colon: "Agentic AI: Build Your First AI Agent" -> "Agentic AI".
    if ":" in title:
        head = title.split(":", 1)[0].strip()
        if head and len(head) + len(tail) <= TITLE_MAX:
            return f"{head}{tail}"
    # Otherwise cut at a natural phrase boundary (before "and", "with", "for", ...),
    # never leaving a dangling connector word.
    plain_tail = f" | {SITE}"
    words = title.split()
    prefixes = []
    for i in range(2, len(words) + 1):
        if i < len(words) and words[i].lower().strip(",") not in _BOUNDARY_WORDS:
            continue
        if words[i - 1].lower().strip(",") in _BOUNDARY_WORDS:
            continue
        prefixes.append((i, " ".join(words[:i]).rstrip(",;:-–—&")))
    with_word = [p for p in prefixes if len(p[1]) + len(tail) <= TITLE_MAX]
    without = [p for p in prefixes if len(p[1]) + len(plain_tail) <= TITLE_MAX]
    best = with_word[-1] if with_word else None
    alt = without[-1] if without else None
    if alt and (best is None or alt[0] - best[0] >= 2):
        return f"{alt[1]}{plain_tail}"
    if best:
        return f"{best[1]}{tail}"
    head = _trim_words(title, TITLE_MAX - len(tail))
    if head:
        return f"{head}{tail}"
    return _trim_words(full, TITLE_MAX)


def seo_description(w: Workshop) -> str:
    """120–155 chars, built from duration/audience + tagline + overview."""
    who = "colleges and schools" if len(w.audience_list) > 1 else ("schools" if w.is_school else "colleges")
    lead = f"{w.duration_label} step-by-step workshop for {who}: "
    text = " ".join(f"{lead}{w.tagline} {w.overview}".split())
    if len(text) <= DESC_MAX:
        out = text
    else:
        out = _trim_words(text, DESC_MAX - 1).rstrip(".") + "…"
    if len(out) < DESC_MIN:
        out = _trim_words(f"{out} Run on your campus — book via WhatsApp.", DESC_MAX)
    return out


def _duration_range(ws) -> str:
    mins = sorted({int(w.duration_minutes or 0) for w in ws if w.duration_minutes})
    if not mins:
        return ""
    return f"{mins[0]} min" if mins[0] == mins[-1] else f"{mins[0]}–{mins[-1]} min"


def program_context() -> dict:
    program = WorkshopProgram.current()
    return {
        "program": program,
        "free_left": program.free_sessions_left,
        "free_total": program.free_sessions_total,
        "free_open": program.is_free_open,
    }


def whatsapp_booking(w: Workshop | None, page_url: str) -> dict:
    """Prefilled WhatsApp booking link + the message template the JS form fills in."""
    number = getattr(settings, "CONTACT_WHATSAPP_NUMBER", "")
    if w is not None:
        intro = (f'Hi HandMadeProjects, we would like to book the "{w.title}" workshop '
                 f"({w.duration_label} session) for our institution.")
    else:
        intro = "Hi HandMadeProjects, we would like to book a workshop for our institution."
    fields = ["Institution: ", "City: ", "Number of students: ", "Preferred month: "]
    message = "\n".join([intro, ""] + fields + ["", f"Page: {page_url}"])
    return {
        "number": number,
        "intro": intro,
        "page_url": page_url,
        "message": message,
        "url": f"https://wa.me/{number}?text={quote(message)}",
    }


def _json_ld(data) -> str:
    payload = json.dumps(data, ensure_ascii=False)
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return mark_safe(f'<script type="application/ld+json">{payload}</script>')


def _abs(request, path: str) -> str:
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return request.build_absolute_uri(path)


def og_image_url(request, w: Workshop | None = None) -> str:
    if w is not None and w.image:
        return w.image
    thumb = w.thumb if w is not None else None
    if thumb:
        return _abs(request, thumb["src"])
    return _abs(request, static("mainapp/img/workshop-og.webp"))


def follow_on_links(titles) -> list:
    wanted = {str(t).strip().lower(): str(t).strip() for t in (titles or []) if str(t).strip()}
    if not wanted:
        return []
    found = {}
    for Model in ALL_PRODUCT_MODELS:
        for p in Model.objects.only("prodid", "productname", "mainimgbasetxt"):
            key = (p.productname or "").strip().lower()
            if key in wanted and key not in found:
                found[key] = p
    out = []
    for key, original in wanted.items():
        p = found.get(key)
        if p is not None:
            out.append({"title": original, "url": p.get_absolute_url(), "category": p.category_name})
    return out


# ---------------------------------------------------------------- Task 22: sessions, brochure, events

BROCHURE_DIR = "mainapp/brochures"
RECENT_SESSIONS = 6


def brochure_link(w: Workshop) -> dict:
    """Static PDF when it was generated (manage.py build_brochures), else the print page."""
    from django.contrib.staticfiles import finders
    from django.urls import reverse

    path = f"{BROCHURE_DIR}/{w.slug}.pdf"
    if w.slug and finders.find(path):
        try:
            url = static(path)
        except ValueError:  # manifest storage without an entry for a new file
            url = "/" + settings.STATIC_URL.strip("/") + "/" + path
        return {"url": url, "is_pdf": True}
    return {"url": reverse("workshop_brochure", kwargs={"slug": w.slug}), "is_pdf": False}


def _published_sessions():
    return WorkshopSession.objects.filter(is_published=True).select_related("workshop")


def recent_sessions(workshop: Workshop | None = None, limit: int = RECENT_SESSIONS) -> list:
    """Delivered sessions (date in the past or today), newest first."""
    from django.utils import timezone
    qs = _published_sessions().filter(date__lte=timezone.localdate())
    if workshop is not None:
        qs = qs.filter(workshop=workshop)
    return list(qs.order_by("-date")[:limit])


def upcoming_public_sessions(workshop: Workshop | None = None, limit: int = 6) -> list:
    from django.utils import timezone
    qs = _published_sessions().filter(is_public=True, date__gte=timezone.localdate())
    if workshop is not None:
        qs = qs.filter(workshop=workshop)
    return list(qs.order_by("date", "start_time")[:limit])


def session_event(request, s: WorkshopSession, w: Workshop | None) -> dict | None:
    """schema.org Event for an eligible session only (public, upcoming, in person, booking URL)."""
    if not s.is_event_eligible:
        return None
    if s.start_time:
        start = f"{s.date.isoformat()}T{s.start_time.strftime('%H:%M:%S')}+05:30"
    else:
        start = s.date.isoformat()
    address = {"@type": "PostalAddress", "addressCountry": "IN"}
    if s.venue_address:
        address["streetAddress"] = s.venue_address
    if s.city:
        address["addressLocality"] = s.city
    place_name = s.institution if (s.show_institution and s.institution) else (s.city or "Venue")
    event = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": s.display_title,
        "startDate": start,
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "eventStatus": "https://schema.org/EventScheduled",
        "location": {"@type": "Place", "name": place_name, "address": address},
        "organizer": {"@type": "Organization", "name": SITE, "url": request.build_absolute_uri("/")},
        "offers": {"@type": "Offer", "url": s.booking_url, "availability": "https://schema.org/InStock"},
    }
    if w is not None:
        event["description"] = w.tagline or w.overview[:200]
        event["url"] = request.build_absolute_uri(w.get_absolute_url())
        thumb = w.thumb
        if w.image or thumb:
            event["image"] = [og_image_url(request, w)]
    return event


def _qr_svg(url: str) -> str:
    try:
        import segno
    except ImportError:  # pragma: no cover - optional dependency
        return ""
    qr = segno.make(url, error="m")
    return qr.svg_inline(scale=3, border=1, dark="#0f172a", light="#ffffff", omitsize=False)


def _thumb_jpeg_data_uri(w: Workshop, width: int = 560) -> str:
    """Small JPEG of the static thumb, so Chromium embeds it as-is and the PDF stays light."""
    import base64
    import io

    from django.contrib.staticfiles import finders
    try:
        from PIL import Image
    except ImportError:  # pragma: no cover
        return ""
    path = finders.find(f"{Workshop.THUMB_DIR}/{w.slug}-640.webp") or finders.find(f"{Workshop.THUMB_DIR}/{w.slug}.webp")
    if not path:
        return ""
    try:
        with Image.open(path) as im:
            im = im.convert("RGB")
            im.thumbnail((width, width))
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=72, optimize=True, progressive=True)
    except (OSError, ValueError):
        return ""
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def workshop_brochure(request, slug):
    """WS-03: 1-page A4 print-ready brochure (also the source of the static PDFs)."""
    w = Workshop.objects.filter(slug=slug, is_published=True).first()
    if w is None:
        raise Http404("Workshop not found")
    w.topic = primary_topic(w)
    base = public_base(request)
    page_url = base + w.get_absolute_url()
    modules = [m for m in (w.modules or []) if m.get("topics")]
    return render(request, "sections/workshop_brochure.html", {
        "w": w,
        "modules": modules,
        "page_url": page_url,
        "site_url": base,
        "qr_svg": mark_safe(_qr_svg(page_url)),
        "thumb_url": _thumb_jpeg_data_uri(w) or (abs_url(request, w.thumb["src_sm"]) if w.thumb else ""),
        **program_context(),
    })


# ---------------------------------------------------------------- listing

def _qs_url(base_params: dict, **changes) -> str:
    params = {k: v for k, v in base_params.items() if v}
    for k, v in changes.items():
        if v:
            params[k] = v
        else:
            params.pop(k, None)
    return "?" + urlencode(params) if params else "?"


def workshop_list(request):
    aud = (request.GET.get("aud") or "").strip().lower()
    if aud not in {"college", "school"}:
        aud = ""
    topic = (request.GET.get("topic") or "").strip().lower()
    if topic not in TOPIC_BY_SLUG:
        topic = ""
    length = (request.GET.get("length") or "").strip().lower()
    if length not in LENGTH_BY_SLUG:
        length = ""
    current = {"aud": aud, "topic": topic, "length": length}

    all_ws = list(Workshop.objects.filter(is_published=True))
    for w in all_ws:
        w.topic_slugs = workshop_topics(w)
        w.length_slug = length_slug(w)
        w.topic = primary_topic(w)

    def matches(w, skip=None):
        if skip != "aud" and aud and aud not in w.audience_list:
            return False
        if skip != "topic" and topic and topic not in w.topic_slugs:
            return False
        if skip != "length" and length and w.length_slug != length:
            return False
        return True

    results = [w for w in all_ws if matches(w)]

    aud_chips = [{
        "slug": "", "label": "All", "icon": "fa-solid fa-layer-group",
        "count": sum(1 for w in all_ws if matches(w, skip="aud")),
        "active": not aud, "url": _qs_url(current, aud=""),
    }] + [{
        "slug": a["slug"], "label": a["short"], "icon": a["icon"],
        "count": sum(1 for w in all_ws if matches(w, skip="aud") and a["slug"] in w.audience_list),
        "active": aud == a["slug"],
        "url": _qs_url(current, aud="" if aud == a["slug"] else a["slug"]),
    } for a in AUDIENCES]
    topic_chips = [{
        "slug": t["slug"], "label": t["label"], "icon": t["icon"],
        "count": sum(1 for w in all_ws if matches(w, skip="topic") and t["slug"] in w.topic_slugs),
        "active": topic == t["slug"],
        "url": _qs_url(current, topic="" if topic == t["slug"] else t["slug"]),
    } for t in TOPIC_GROUPS]
    length_chips = [{
        "slug": x["slug"], "label": x["label"], "icon": "fa-regular fa-clock",
        "count": sum(1 for w in all_ws if matches(w, skip="length") and w.length_slug == x["slug"]),
        "active": length == x["slug"],
        "url": _qs_url(current, length="" if length == x["slug"] else x["slug"]),
    } for x in LENGTHS]

    active_filters = []
    if aud:
        active_filters.append({"label": label_for(aud), "remove_url": _qs_url(current, aud="")})
    if topic:
        active_filters.append({"label": TOPIC_BY_SLUG[topic]["label"], "remove_url": _qs_url(current, topic="")})
    if length:
        active_filters.append({"label": LENGTH_BY_SLUG[length]["label"], "remove_url": _qs_url(current, length="")})

    page_url = request.build_absolute_uri(request.path)
    prog = program_context()
    elements = [{
        "@type": "ListItem", "position": i + 1, "name": w.title, "url": _abs(request, w.get_absolute_url()),
    } for i, w in enumerate(results)]
    schema = _json_ld({
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Workshops for colleges and schools",
        "url": page_url,
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(elements), "itemListElement": elements},
    })

    ctx = {
        "workshops": results,
        "total_count": len(all_ws),
        "college_count": sum(1 for w in all_ws if "college" in w.audience_list),
        "school_count": sum(1 for w in all_ws if "school" in w.audience_list),
        "aud": aud,
        "aud_chips": aud_chips,
        "topic_chips": topic_chips,
        "length_chips": length_chips,
        "duration_range": _duration_range(all_ws),
        "active_filters": active_filters,
        "clear_url": request.path,
        "page_title": "Workshops for Colleges & Schools | HandMadeProjects",
        "meta_description": (
            "Short 40–60 min step-by-step workshops on IoT, local servers, AI, PCB design and robotics "
            + ("for colleges and schools. Free community initiative — book on WhatsApp."
               if prog["free_open"] else
               "for colleges and schools, on your campus. Request a quote on WhatsApp.")
        ),
        "og_image": og_image_url(request),
        "schema": schema,
        "booking": whatsapp_booking(None, page_url),
        "wa": wa_cta(kind="workshop", title="A workshop for our institution", url=page_url,
                     source="workshops-list"),
        "recent_sessions": recent_sessions(),
        "upcoming_sessions": upcoming_public_sessions(),
        **prog,
    }
    return render(request, "workshops/list.html", ctx)


# ---------------------------------------------------------------- detail

def workshop_detail(request, slug):
    w = Workshop.objects.filter(slug=slug, is_published=True).first()
    if w is None:
        raise Http404("Workshop not found")
    w.topic = primary_topic(w)
    page_url = request.build_absolute_uri(w.get_absolute_url())
    prog = program_context()

    modules = [{
        "title": m.get("title") or "",
        "duration_min": int(m.get("duration_min") or 0),
        "topics": m.get("topics") or [],
    } for m in (w.modules or [])]

    title = seo_title(w.title)
    description = seo_description(w)
    image = og_image_url(request, w)
    workload = f"PT{int(w.duration_minutes or 0)}M"
    modes = set(w.mode or [])
    course_mode = "Blended" if ("hybrid" in modes or len(modes) > 1) else ("Online" if modes == {"online"} else "Onsite")
    course = {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": w.title,
        "description": description,
        "url": page_url,
        "image": image,
        "inLanguage": "en",
        "educationalLevel": ", ".join(w.level_labels) or None,
        "teaches": w.learning_outcomes or None,
        "timeRequired": workload,
        "provider": {"@type": "Organization", "name": SITE, "sameAs": request.build_absolute_uri("/")},
        "offers": (
            {"@type": "Offer", "category": "Free", "price": 0, "priceCurrency": "INR"}
            if prog["free_open"] else {"@type": "Offer", "category": "Paid"}
        ),
        "hasCourseInstance": {
            "@type": "CourseInstance",
            "courseMode": course_mode,
            "courseWorkload": workload,
        },
    }
    course = {k: v for k, v in course.items() if v is not None}
    blocks = [course]
    if w.faq:
        blocks.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [{
                "@type": "Question", "name": f.get("q", ""),
                "acceptedAnswer": {"@type": "Answer", "text": f.get("a", "")},
            } for f in w.faq if f.get("q")],
        })
    blocks.append({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": request.build_absolute_uri("/")},
            {"@type": "ListItem", "position": 2, "name": "Workshops",
             "item": request.build_absolute_uri("/workshops/")},
            {"@type": "ListItem", "position": 3, "name": w.title, "item": page_url},
        ],
    })

    upcoming = upcoming_public_sessions(w)
    for sess in upcoming:
        ev = session_event(request, sess, w)
        if ev:
            blocks.append(ev)

    my_aud = set(w.audience_list)
    related = [x for x in Workshop.objects.filter(is_published=True).exclude(pk=w.pk)
               if my_aud & set(x.audience_list)]
    my_topics = set(workshop_topics(w))
    related.sort(key=lambda x: (-len(my_topics & set(workshop_topics(x))), x.sort_order))
    for r in related:
        r.topic = primary_topic(r)

    ctx = {
        "w": w,
        "modules": modules,
        "teaching_minutes": sum(m["duration_min"] for m in modules),
        "page_title": title,
        "meta_description": description,
        "og_image": image,
        "schema": mark_safe("".join(_json_ld(b) for b in blocks)),
        "booking": whatsapp_booking(w, page_url),
        "wa": wa_cta(kind="workshop", title=w.title, url=page_url, audience=w.audience_label,
                     source="workshop-page"),
        "brochure": brochure_link(w),
        "poster_url": f"/poster/workshop/{w.slug}/",
        "recent_sessions": recent_sessions(w),
        "upcoming_sessions": upcoming,
        "follow_on": follow_on_links(w.follow_on_projects),
        "related": related[:3],
        **prog,
    }
    return render(request, "workshops/detail.html", ctx)


def featured_workshops(limit=3) -> list:
    """For the homepage teaser: a mix of college and school workshops."""
    ws = list(Workshop.objects.filter(is_published=True))
    college = [w for w in ws if "college" in w.audience_list]
    school = [w for w in ws if "school" in w.audience_list]
    picks = college[:limit - 1] + school[:1]
    if len(picks) < limit:
        picks += [w for w in ws if w not in picks][:limit - len(picks)]
    for w in picks:
        w.topic = primary_topic(w)
    return picks[:limit]
