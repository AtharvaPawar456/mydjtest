"""
Build a self-hosted Font Awesome subset (Task 22, PF-03).

Scans templates / Python / JS for the `fa-<name>` icons the site actually
uses, then writes:
  mainapp/static/mainapp/css/fa-subset.css      (core rules + used icons only)
  mainapp/static/mainapp/fonts/fa/*.woff2        (glyph-subset fonts)
  mainapp/static/mainapp/css/fa-subset.icons.txt (icon list; used by tests)

Sources (FA Free 6.4.0, CC BY 4.0 / SIL OFL 1.1 / MIT) live in tools/fa-src/
(download: see README line in this file's main()). Dev-only: needs fonttools.

    python tools/build_icons.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "fa-src"
OUT_CSS = ROOT / "mainapp/static/mainapp/css/fa-subset.css"
OUT_LIST = ROOT / "mainapp/static/mainapp/css/fa-subset.icons.txt"
OUT_FONTS = ROOT / "mainapp/static/mainapp/fonts/fa"
SCAN = [ROOT / "mainapp/templates", ROOT / "mainapp", ROOT / "mainapp/static/mainapp/js", ROOT / "project-ideas"]
SCAN_EXT = {".html", ".py", ".js", ".json"}
FONTS = ["fa-solid-900.woff2", "fa-regular-400.woff2", "fa-brands-400.woff2"]

ICON_RE = re.compile(r"(?<![\w-])fa-([a-z0-9]+(?:-[a-z0-9]+)*)")
RULE_RE = re.compile(r"([^{}]+)\{([^{}]*)\}")
CONTENT_RE = re.compile(r'^content:"\\([0-9a-f]+)"$')


def used_icons() -> set[str]:
    found: set[str] = set()
    seen: set[Path] = set()
    for base in SCAN:
        for p in base.rglob("*"):
            if p in seen or p.suffix not in SCAN_EXT or "migrations" in p.parts or "tests" in p.parts:
                continue
            seen.add(p)
            try:
                found.update(ICON_RE.findall(p.read_text(encoding="utf-8", errors="ignore")))
            except OSError:
                pass
    return found


def main() -> int:
    css_path = SRC / "all.min.css"
    if not css_path.exists():
        print("Missing tools/fa-src/ — download all.min.css and webfonts/*.woff2 from "
              "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/", file=sys.stderr)
        return 1
    css = css_path.read_text(encoding="utf-8")
    header = css[: css.index("*/") + 2]
    used = used_icons()

    keep, icon_names, codepoints = [], set(), set()
    for sel, body in RULE_RE.findall(css):
        sel, body = sel.strip(), body.strip()
        m = CONTENT_RE.match(body)
        if m and ":before" in sel:
            names = [s.strip()[4:-len(":before")] for s in sel.split(",") if s.strip().startswith(".fa-")]
            hit = [n for n in names if n in used]
            if hit:
                keep.append(",".join(f".fa-{n}:before" for n in hit) + "{" + body + "}")
                icon_names.update(hit)
                codepoints.add(int(m.group(1), 16))
            continue
        if sel.startswith("@font-face"):
            # Only the FA6 woff2 faces; drop FA5/v4 compatibility faces and .ttf fallbacks.
            if "Font Awesome 6" not in body:
                continue
            body = re.sub(r"src:[^;]+", lambda mm: "src:url(../fonts/fa/%s.woff2) format(\"woff2\")"
                          % re.search(r"(fa-[a-z]+-\d+)\.woff2", mm.group()).group(1), body)
            body = body.replace("font-display:block", "font-display:swap")
        keep.append(sel + "{" + body + "}")

    # Re-attach @keyframes etc. that contain nested braces (RULE_RE skips them).
    for kf in re.findall(r"@keyframes [\w-]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", css):
        keep.append(kf)

    OUT_CSS.parent.mkdir(parents=True, exist_ok=True)
    OUT_CSS.write_text(header + "\n" + "".join(keep) + "\n", encoding="utf-8")
    OUT_LIST.write_text("\n".join(sorted(icon_names)) + "\n", encoding="utf-8")

    from fontTools import subset
    OUT_FONTS.mkdir(parents=True, exist_ok=True)
    for name in FONTS:
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["*"]
        font = subset.load_font(str(SRC / name.replace(".woff2", ".ttf")), opts)
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=sorted(codepoints))
        sub.subset(font)
        subset.save_font(font, str(OUT_FONTS / name), opts)

    version_font_urls()
    size = OUT_CSS.stat().st_size + sum((OUT_FONTS / n).stat().st_size for n in FONTS)
    missing = sorted(n for n in used if n not in icon_names)
    print(f"icons kept: {len(icon_names)}  total bytes: {size:,}")
    print("unmatched fa-* tokens (utility classes or typos):", " ".join(missing))
    return 0


def version_font_urls() -> None:
    """Add ?v=<content hash> to each font url() in the CSS (Task 27).

    Fonts are cached for a year, so a re-subset font must get a new URL or
    returning visitors would keep the old glyphs and new icons would be blank.
    """
    import hashlib

    def repl(m):
        path = OUT_FONTS / f"{m.group(1)}.woff2"
        v = hashlib.md5(path.read_bytes()).hexdigest()[:10]
        return f"url(../fonts/fa/{m.group(1)}.woff2?v={v})"

    css = OUT_CSS.read_text(encoding="utf-8")
    OUT_CSS.write_text(re.sub(r"url\(\.\./fonts/fa/([\w-]+)\.woff2(?:\?v=\w+)?\)", repl, css), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
