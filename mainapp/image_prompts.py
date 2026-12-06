"""
AI image-prompt pack for placeholder projects (Task 18, item 1b).

`build_prompt_rows()` yields one row per project whose main image is still the
generic placeholder, with the hmp_assets file path the real photo should be
uploaded to and a text-to-image prompt built from the project's own parts list.
Written to CSV by `manage.py make_project_covers --prompts <path>`; the
finished image URLs go back in with `manage.py attach_project_images <csv>`.
"""
from __future__ import annotations

import csv
import re
from html import unescape

from django.utils.html import strip_tags

from .covers import is_placeholder
from .product_catalog import ALL_PRODUCT_MODELS

PROMPT_COLUMNS = (
    "table", "prodid", "category", "productname", "suggested_filename", "prompt",
    "image_url", "gallery_urls",  # left blank: filled in after upload, then fed to attach_project_images
)

ASSET_ROOT = "assets/project_data"

# First paragraph of ai-img-gen.txt (repo root) — the house style for real
# hardware prototypes. [DEVICE NAME] is filled per project.
HARDWARE_TEMPLATE = (
    "A realistic engineering prototype of a [DEVICE NAME] built using actual electronics "
    "and DIY materials, featuring visible ESP32/Arduino development board, jumper wires, "
    "sensors, modules, and functional mechanical parts assembled on a white breadboard or "
    "prototype PCB, handcrafted using acrylic sheets, foam board, 3D-printed components, "
    "cardboard, PVC pipes, or laser-cut parts instead of a polished commercial enclosure, "
    "photographed on a clean white tabletop with a plain white background under soft indoor "
    "lighting, slight natural shadows, realistic colors, authentic hardware appearance, "
    "engineering project demonstration, DSLR photography, ultra detailed, sharp focus, "
    "no people, no CGI, no futuristic design, no luxury product styling."
)

# Same style, adapted for school science-fair / craft models built by students.
SCHOOL_TEMPLATE = (
    "A realistic school science-fair working model of a [DEVICE NAME], handmade by a "
    "student from everyday materials, clearly showing [PARTS], neatly assembled on a "
    "cardboard or thermocol base with hand-written labels, slightly imperfect handcrafted "
    "finish, photographed on a clean white tabletop with a plain white background under "
    "soft indoor lighting, slight natural shadows, realistic colors, DSLR photography, "
    "sharp focus, no people, no CGI, no polished commercial product."
)

# Software / simulation projects have no physical build: show the result on screen.
SCREEN_TEMPLATE = (
    "A realistic photo of a laptop on a clean white desk showing the [DEVICE NAME] "
    "[SCREEN] on screen, readable charts and labelled panels, built with [PARTS], "
    "soft indoor lighting, slight natural shadows, realistic colors, shallow depth of field, "
    "DSLR photography, sharp focus, no people, no CGI, no futuristic holograms, "
    "no stock-photo styling."
)

_SIM_HINTS = ("matlab", "simulink", "simulation", "proteus", "ltspice", "psim", "ansys", "cfd", "fea")


def _section(html: str, names: tuple[str, ...]) -> str:
    """Plain text of the first <h2>Name</h2><p>…</p> block in stored prodinfo HTML."""
    for name in names:
        m = re.search(
            rf"<h2[^>]*>\s*{re.escape(name)}\s*</h2>\s*<p[^>]*>(.*?)</p>",
            html or "", flags=re.I | re.S,
        )
        if m:
            return re.sub(r"\s+", " ", unescape(strip_tags(m.group(1)))).strip()
    return ""


def key_parts(product, limit: int = 6) -> list[str]:
    """Real components/materials for the prompt: components field, else Tech/Materials."""
    raw = (getattr(product, "components", "") or "").strip()
    if raw and raw != "*":
        text = unescape(strip_tags(raw.replace(";", ",")))
    else:
        text = _section(product.prodinfo, ("Tech", "Materials", "Components", "Tools"))
    parts = []
    for chunk in re.split(r",|\n", text):
        # drop URLs and "(adult)"-style notes; keep the noun phrase
        chunk = re.sub(r"https?://\S+|\([^)]*\)", "", chunk).strip(" .-*")
        if chunk and chunk.lower() not in {p.lower() for p in parts}:
            parts.append(chunk)
        if len(parts) >= limit:
            break
    return parts


def _is_screen_project(product, parts) -> bool:
    if product.category_slug in ("software", "simulation"):
        return True
    blob = " ".join(parts).lower()
    return product.category_slug == "electrical" and any(h in blob for h in _SIM_HINTS)


def build_prompt(product) -> str:
    from .covers import smart_title

    name = smart_title(product.productname or "")
    parts = key_parts(product)
    parts_txt = ", ".join(parts) if parts else "its main components"
    if _is_screen_project(product, parts):
        if product.category_slug != "software":
            screen = "simulation results and waveforms"
        elif getattr(product, "is_school", False):
            screen = "finished student project"
        else:
            screen = "application dashboard"
        return SCREEN_TEMPLATE.replace("[DEVICE NAME]", name).replace("[SCREEN]", screen).replace("[PARTS]", parts_txt)
    if getattr(product, "is_school", False) or product.category_slug in ("science", "craft"):
        return SCHOOL_TEMPLATE.replace("[DEVICE NAME]", name).replace("[PARTS]", parts_txt)
    device = f"{name} (with {parts_txt})" if parts else name
    return HARDWARE_TEMPLATE.replace("[DEVICE NAME]", device)


def suggested_filename(product) -> str:
    """hmp_assets convention: assets/project_data/<cat>/_<id>_<Name_With_Underscores>/file_1.jpg"""
    folder = re.sub(r"[^A-Za-z0-9]+", "_", product.productname or "project").strip("_")
    return f"{ASSET_ROOT}/{product.category_slug}/_{product.prodid}_{folder}/file_1.jpg"


def build_prompt_rows():
    for Model in ALL_PRODUCT_MODELS:
        for p in Model.objects.order_by("prodid"):
            if not is_placeholder(p.mainimgbasetxt):
                continue
            yield {
                "table": Model.__name__,
                "prodid": p.prodid,
                "category": Model.category_slug,
                "productname": p.productname,
                "suggested_filename": suggested_filename(p),
                "prompt": build_prompt(p),
                "image_url": "",
                "gallery_urls": "",
            }


def write_prompt_csv(path) -> int:
    rows = list(build_prompt_rows())
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=PROMPT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)
