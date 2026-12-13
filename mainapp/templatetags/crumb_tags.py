"""{% breadcrumbs "Label" "/url/" ... "Current page" %} — visible trail + JSON-LD (Task 22, GS-09)."""
import json

from django import template

register = template.Library()


@register.inclusion_tag("systemsetup/_breadcrumbs.html", takes_context=True)
def breadcrumbs(context, *args):
    request = context.get("request")
    args = list(args)
    crumbs = []
    while args:
        label = args.pop(0)
        url = args.pop(0) if args else ""
        crumbs.append({"label": str(label), "url": str(url or "")})
    if crumbs:
        crumbs[-1]["url"] = crumbs[-1]["url"] or (request.path if request else "")

    def absu(u):
        return request.build_absolute_uri(u) if request and u else u

    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": absu("/")}]
    for i, c in enumerate(crumbs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": c["label"], "item": absu(c["url"])})
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}
    # Escape "<" so a label can never close the <script> element.
    crumbs_json = json.dumps(data, ensure_ascii=False).replace("<", "\u003c")
    return {"crumbs": crumbs, "crumbs_json": crumbs_json}
