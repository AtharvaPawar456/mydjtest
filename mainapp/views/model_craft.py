"""/model-craft/ (Task 23): paginated grid of concept renders of paper and cardboard models.

Image-only category: no product pages. The list lives in project-ideas/model_craft.json
(generated from the hmp_assets repo); thumbnails are resized by the existing wsrv.nl helper.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from django.core.paginator import Paginator
from django.shortcuts import render

PER_PAGE = 48
NOTE = "Concept render — inspiration, not a real student build."


@lru_cache(maxsize=1)
def _manifest() -> tuple[str, tuple[str, ...]]:
    path = Path(settings.BASE_DIR) / "project-ideas" / "model_craft.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "", ()
    return data.get("base", ""), tuple(data.get("files", ()))


def model_craft_items() -> list[dict]:
    base, files = _manifest()
    return [
        {"src": base + name, "n": i,
         "alt": f"Concept render {i} of a paper and cardboard model",
         "caption": f"Model {i} · {NOTE}"}
        for i, name in enumerate(files, start=1)
    ]


def model_craft(request):
    page = Paginator(model_craft_items(), PER_PAGE).get_page(request.GET.get("page"))
    return render(request, "catalog/model_craft.html", {"page": page, "note": NOTE, "total": page.paginator.count})
