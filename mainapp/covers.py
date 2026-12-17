"""
Branded cover images for projects that only have the generic placeholder
photo (Task 18, item 1).

Covers are rendered once with Pillow by `manage.py make_project_covers` into
mainapp/static/mainapp/covers/<category>/<prodid>.webp and served as static
files (hashed + 1-year cache in production). Nothing in the database changes:
`ProductBase.display_image` prefers a real `mainimgbasetxt`, falls back to the
cover, then to the original placeholder.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

from django.conf import settings

PLACEHOLDER_MARK = "promoimg"
COVER_W, COVER_H = 1200, 900
COVER_STATIC_DIR = "mainapp/covers"  # relative to the static root / app static dir


def is_placeholder(src: str | None) -> bool:
    s = (src or "").strip().lower()
    return PLACEHOLDER_MARK in s


def cover_static_path(category_slug: str, prodid) -> str:
    """Path relative to STATIC (what `{% static %}` takes)."""
    return f"{COVER_STATIC_DIR}/{category_slug}/{prodid}.webp"


def cover_file(category_slug: str, prodid) -> Path:
    """Where the generator writes a cover: the hmp_assets checkout (Task 27).
    Run `manage.py sync_remote_assets` and push hmp_assets afterwards."""
    from .remote_assets import site_dir
    return site_dir() / cover_static_path(category_slug, prodid)


def cover_url(category_slug: str, prodid) -> str | None:
    """GitHub URL of the uploaded cover, or None when there is none."""
    from .remote_assets import remote_url
    return remote_url(cover_static_path(category_slug, prodid))


# ---------------------------------------------------------------- text helpers

# Words that must keep a specific spelling regardless of the source casing.
_ACRONYMS = {
    w.lower(): w
    for w in (
        "LED LEDs IoT AI DC AC MPPT PCB ESP32 ESP8266 RFID GPS BMS EV EVs PWM LLC IR ML RAG UI API GSM "
        "OLED LCD PLC ECG MQTT BLE Wi-Fi WiFi NFC GSM SMS OTP CNC PID RF UV PV CO2 LPG LoRa LoRaWAN "
        "IMU DHT11 DHT22 HC-SR04 NodeMCU STM32 SCADA HMI CAD CFD FEA NLP GenAI LLM 2FA SQL HTML CSS "
        "AR VR 3D 2D OCR QR USB UPS SMPS BLDC IGBT MOSFET ADC DAC SPI I2C UART CAN OBD TDS pH KiCad "
        "Arduino Raspberry Pi YOLO OpenCV TinyML ESP32-CAM DIY STEM"
    ).split()
}
_SMALL = {"a", "an", "and", "as", "at", "by", "for", "in", "of", "on", "or", "the", "to", "vs", "via", "with"}


def smart_title(name: str) -> str:
    """Title-case a project name while keeping acronyms (LED, IoT, MPPT …) intact."""
    words = re.split(r"(\s+|-|/|\(|\))", (name or "").strip())
    out = []
    first = True
    for w in words:
        if not w or re.fullmatch(r"\s+|-|/|\(|\)", w):
            out.append(w)
            continue
        key = w.lower().strip(":,.")
        tail = w[len(w.rstrip(":,.")):]
        if key in _ACRONYMS:
            out.append(_ACRONYMS[key] + tail)
        elif not first and key in _SMALL:
            out.append(key + tail)
        elif w.isupper() and len(w) <= 5:
            out.append(w)  # keep unknown short acronyms the author capitalised
        elif re.search(r"[a-z][A-Z]", w):
            out.append(w)  # deliberate mixed case: ScratchJr, iPhone, LabVIEW
        else:
            out.append(w[:1].upper() + w[1:].lower() if w[:1].isalpha() else w)
        first = False
    return "".join(out)


# ---------------------------------------------------------------- palettes

# (top-left colour, bottom-right colour, accent) per category
PALETTES = {
    "hardware": ((15, 118, 110), (14, 37, 74), (94, 234, 212)),        # teal -> deep navy
    "electrical": ((180, 83, 9), (69, 26, 3), (253, 224, 71)),          # amber -> brown
    "mechanical": ((51, 65, 85), (15, 23, 42), (148, 163, 184)),        # steel slate
    "software": ((67, 56, 202), (30, 27, 75), (165, 180, 252)),         # indigo
    "simulation": ((126, 34, 206), (46, 16, 101), (216, 180, 254)),     # violet
    "science": ((234, 88, 12), (190, 24, 93), (254, 215, 170)),         # warm orange -> pink (school)
    "craft": ((219, 39, 119), (124, 45, 18), (251, 207, 232)),          # pink -> terracotta (school)
}
SCHOOL_SOFTWARE = ((5, 150, 105), (30, 64, 175), (167, 243, 208))     # coding for kids: green -> blue
CATEGORY_LABELS = {
    "hardware": "Hardware · IoT", "electrical": "Electrical", "mechanical": "Mechanical",
    "software": "Software", "simulation": "Simulation", "science": "Science", "craft": "Craft",
}
SHORT_LEVELS = {
    "diploma": "Diploma", "be": "BE / BTech", "final-year": "Final year", "pg": "PG",
    "class-1-4": "Class 1–4", "class-5-7": "Class 5–7", "class-8-10": "Class 8–10", "class-11-12": "Class 11–12",
}


def _palette(product):
    cat = getattr(product, "category_slug", "") or "hardware"
    if cat == "software" and getattr(product, "is_school", False):
        return SCHOOL_SOFTWARE
    return PALETTES.get(cat, PALETTES["hardware"])


# ---------------------------------------------------------------- rendering

def _font(size: int, weight: str = "Bold"):
    from PIL import ImageFont

    path = Path(settings.BASE_DIR) / "mainapp" / "static" / "mainapp" / "fonts" / "inter-latin-var.woff2"
    try:
        f = ImageFont.truetype(str(path), size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        return f
    except Exception:
        return ImageFont.load_default(size=size)


def _gradient(w, h, c1, c2):
    from PIL import Image

    # Small diagonal gradient, upscaled (smooth and fast).
    sw, sh = 64, 48
    g = Image.new("RGB", (sw, sh))
    px = g.load()
    for y in range(sh):
        for x in range(sw):
            t = (x / (sw - 1)) * 0.6 + (y / (sh - 1)) * 0.4
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return g.resize((w, h), Image.BICUBIC)


def _motif(draw, cat, cx, cy, r, colour):
    """Large, simple line-art motif per category (drawn, no external assets)."""
    lw = max(6, r // 14)
    if cat in ("hardware", "simulation") or cat not in PALETTES:
        # microchip with pins
        s = r * 0.62
        draw.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], radius=r * 0.12, outline=colour, width=lw)
        inner = s * 0.45
        draw.rounded_rectangle([cx - inner, cy - inner, cx + inner, cy + inner], radius=r * 0.06, outline=colour, width=lw)
        for i in range(5):
            o = -s * 0.7 + i * (s * 1.4 / 4)
            for (x1, y1, x2, y2) in (
                (cx + o, cy - s, cx + o, cy - s - r * 0.28), (cx + o, cy + s, cx + o, cy + s + r * 0.28),
                (cx - s, cy + o, cx - s - r * 0.28, cy + o), (cx + s, cy + o, cx + s + r * 0.28, cy + o),
            ):
                draw.line([x1, y1, x2, y2], fill=colour, width=lw)
        if cat == "simulation":
            pts = [(cx - inner + k * (2 * inner / 40), cy + math.sin(k / 40 * 2 * math.pi * 2) * inner * 0.55) for k in range(41)]
            draw.line(pts, fill=colour, width=lw)
    elif cat == "electrical":
        bolt = [(0.10, -1.0), (-0.55, 0.12), (-0.05, 0.12), (-0.25, 1.0), (0.55, -0.22), (0.05, -0.22), (0.30, -1.0)]
        draw.polygon([(cx + x * r * 0.75, cy + y * r * 0.9) for x, y in bolt], outline=colour, width=lw)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=colour, width=lw)
    elif cat == "mechanical":
        # gear: square-ish teeth (4 points per tooth)
        teeth = 10
        pts = []
        step = 2 * math.pi / teeth
        for k in range(teeth):
            a0 = k * step
            for frac, rr in ((0.00, 0.74), (0.12, 0.95), (0.38, 0.95), (0.50, 0.74)):
                a = a0 + frac * step
                pts.append((cx + r * rr * math.cos(a), cy + r * rr * math.sin(a)))
            a = a0 + step
            pts.append((cx + r * 0.74 * math.cos(a - step * 0.0001), cy + r * 0.74 * math.sin(a - step * 0.0001)))
        draw.polygon(pts, outline=colour, width=lw)
        draw.ellipse([cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32], outline=colour, width=lw)
    elif cat == "software":
        f = _font(int(r * 1.15), "Bold")
        draw.text((cx, cy), "</>", font=f, fill=colour, anchor="mm")
    elif cat == "science":
        # atom
        for ang in (0, 60, 120):
            a = math.radians(ang)
            ell = []
            for k in range(73):
                t = k / 72 * 2 * math.pi
                x, y = r * math.cos(t), r * 0.38 * math.sin(t)
                ell.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
            draw.line(ell, fill=colour, width=lw)
        draw.ellipse([cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12], fill=colour)
    elif cat == "craft":
        # paper star / origami-like facets
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.42
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        draw.polygon(pts, outline=colour, width=lw)
        for k in range(0, 10, 2):
            draw.line([(cx, cy), pts[k]], fill=colour, width=max(3, lw // 2))


def _wrap(draw, text, font, max_w, max_lines):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while draw.textlength(last + "…", font=font) > max_w and " " in last:
            last = last.rsplit(" ", 1)[0]
        lines[-1] = last + "…"
    return lines


def _chips(img, x, y, chips, font, pad_x=22, h=52, gap=14):
    """
    Draw pill chips [(text, fill_rgba, fg_rgb), …]. Fills go on an overlay that is
    alpha-composited, so translucent pills blend instead of overwriting pixels.
    """
    from PIL import Image, ImageDraw

    measure = ImageDraw.Draw(img)
    boxes = []
    for text, fill, fg in chips:
        w = measure.textlength(text, font=font) + pad_x * 2
        boxes.append((x, text, fill, fg, w))
        x += w + gap
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for bx, _t, fill, _fg, w in boxes:
        od.rounded_rectangle([bx, y, bx + w, y + h], radius=h // 2, fill=fill)
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    for bx, text, _fill, fg, _w in boxes:
        d.text((bx + pad_x, y + h / 2), text, font=font, fill=fg, anchor="lm")
    return img


def render_cover(product):
    """Return a Pillow RGB image (1200x900) for `product`."""
    from PIL import Image, ImageDraw, ImageFilter

    c1, c2, accent = _palette(product)
    cat = getattr(product, "category_slug", "") or "hardware"
    img = _gradient(COVER_W, COVER_H, c1, c2).convert("RGBA")

    # Soft glow + faint dot grid for depth.
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([620, -260, 1420, 540], fill=accent + (70,))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.alpha_composite(img, glow)
    grid = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gdr = ImageDraw.Draw(grid)
    for y in range(30, COVER_H, 44):
        for x in range(30, COVER_W, 44):
            gdr.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=(255, 255, 255, 26))
    img = Image.alpha_composite(img, grid)

    # Motif, top-right, translucent.
    mot = Image.new("RGBA", img.size, (0, 0, 0, 0))
    _motif(ImageDraw.Draw(mot), cat, 960, 250, 190, accent + (150,))
    img = Image.alpha_composite(img, mot)

    chip_font = _font(26, "SemiBold")

    # Chips: category, then up to two levels (school: class bands).
    chips = [(CATEGORY_LABELS.get(cat, cat.title()), (255, 255, 255, 240), c2)]
    order = list(SHORT_LEVELS)
    levels = sorted(getattr(product, "level_list", []), key=lambda s: order.index(s) if s in order else 99)
    for s in levels[:2]:
        chips.append((SHORT_LEVELS.get(s, s), (255, 255, 255, 46), (255, 255, 255)))
    img = _chips(img, 70, 70, chips, chip_font)
    d = ImageDraw.Draw(img)

    # Title, bottom-left, auto-sized to fit 3 lines.
    title = smart_title(getattr(product, "productname", "") or "Project")
    max_w = COVER_W - 140
    for size in (84, 76, 68, 60, 54):
        tf = _font(size, "ExtraBold")
        lines = _wrap(d, title, tf, max_w, 3)
        if len(lines) <= 3 and all(d.textlength(l, font=tf) <= max_w for l in lines):
            break
    line_h = int(size * 1.12)
    block_h = line_h * len(lines)
    ty = COVER_H - 150 - block_h
    # accent rule above the title
    d.rounded_rectangle([70, ty - 34, 170, ty - 24], radius=5, fill=accent + (255,))
    for i, line in enumerate(lines):
        d.text((70, ty + i * line_h), line, font=tf, fill=(255, 255, 255))

    # Footer: wordmark + kind.
    wm = _font(30, "Bold")
    d.text((70, COVER_H - 78), "HandMade", font=wm, fill=(255, 255, 255), anchor="ls")
    wx = 70 + d.textlength("HandMade", font=wm)
    d.text((wx, COVER_H - 78), "Projects", font=wm, fill=accent + (255,), anchor="ls")
    kind = "School project" if getattr(product, "is_school", False) else "Step-by-step project guide"
    kf = _font(24, "Medium")
    soft = tuple(int(255 * 0.8 + c * 0.2) for c in c2)  # white blended toward the background
    d.text((COVER_W - 70, COVER_H - 78), kind, font=kf, fill=soft, anchor="rs")

    return img.convert("RGB")


def write_cover(product, force: bool = False) -> tuple[Path, bool]:
    """Render and save the cover. Returns (path, written)."""
    path = cover_file(product.category_slug, product.prodid)
    if path.exists() and not force:
        return path, False
    path.parent.mkdir(parents=True, exist_ok=True)
    im = render_cover(product)
    for q in (80, 74, 68, 62):
        im.save(path, "WEBP", quality=q, method=6)
        if path.stat().st_size <= 45 * 1024:
            break
    return path, True
