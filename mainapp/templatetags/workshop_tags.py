"""Workshops homepage teaser (Task 17): `{% workshop_teaser %}`."""
from django import template

register = template.Library()


@register.inclusion_tag("workshops/_home_teaser.html")
def workshop_teaser(limit=3):
    from ..views.workshops import featured_workshops, program_context

    try:
        workshops = featured_workshops(limit)
        prog = program_context()
    except Exception:  # never break the homepage (e.g. table missing before migrate)
        return {"workshops": []}
    return {"workshops": workshops, **prog}
