"""Friendly 'coming soon' page for optional sections with no content (Task 18)."""
from django.shortcuts import render
from django.urls import NoReverseMatch, reverse

from ..site_stats import section_has_content

SECTION_COPY = {
    "accessories": ("Project Accessories", "We're curating kits, modules and tools that pair with our project guides."),
    "aicontent": ("AI Content & Tools", "Hand-picked AI guides and tools for student builders are on their way."),
    "youtube": ("Video Project Guides", "Video walkthroughs of our project builds are being recorded."),
    "earntasks": ("Earn Tasks", "There are no open earn tasks right now — new ones are posted from time to time."),
}

_RELATED = [
    ("productlist", "All project guides", "Step-by-step builds with components and code"),
    ("college_hub", "College projects", "By year, branch and project type"),
    ("school_hub", "School projects", "Science and craft projects by class band"),
    ("workshop_list", "Workshops", "Hands-on sessions with mentors"),
    ("internship_listing", "Internships", "Learn by building real projects"),
]


def _related_links(exclude: str):
    links = []
    for name, label, hint in _RELATED:
        try:
            links.append({"url": reverse(name), "label": label, "hint": hint})
        except NoReverseMatch:
            continue
    for sec, url_name, hint in (("youtube", "youtube_projects", "Watch project builds"),
                                ("aicontent", "aicontentlist", "AI guides and tools"),
                                ("accessories", "accessories_projects", "Kits and modules")):
        if sec != exclude and section_has_content(sec):
            links.append({"url": reverse(url_name), "label": SECTION_COPY[sec][0], "hint": hint})
    return links[:6]


def coming_soon_or_none(request, section: str):
    """Return a 200 noindex 'coming soon' response when `section` is empty, else None."""
    if section_has_content(section):
        return None
    title, blurb = SECTION_COPY[section]
    return render(request, "systemsetup/coming_soon.html", {
        "section_title": title,
        "section_blurb": blurb,
        "related_links": _related_links(section),
    })
