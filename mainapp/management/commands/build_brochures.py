"""
Save a 1-page A4 PDF brochure for every published workshop (Task 22, WS-03).

Needs a running dev server and Playwright (dev-only):

    python manage.py runserver 8013 --noreload      # in another terminal
    python manage.py build_brochures --base-url http://127.0.0.1:8013

Writes mainapp/static/mainapp/brochures/<slug>.pdf. The workshop page links to
the PDF when it exists, else to the print page /workshops/<slug>/brochure/.
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from mainapp.models import Workshop

# Written into the hmp_assets checkout (Task 27): then run sync_remote_assets and push hmp_assets.
from mainapp.remote_assets import site_dir  # noqa: E402

OUT_DIR = site_dir() / "mainapp" / "brochures"


class Command(BaseCommand):
    help = "Render /workshops/<slug>/brochure/ to static PDFs with Playwright."

    def add_arguments(self, parser):
        parser.add_argument("--base-url", default="http://127.0.0.1:8000")
        parser.add_argument("--slug", action="append", help="Only these workshop slugs (repeatable).")

    def handle(self, *args, **opts):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:  # pragma: no cover
            raise CommandError("Playwright is not installed (pip install playwright; playwright install chromium).") from exc

        base = opts["base_url"].rstrip("/")
        qs = Workshop.objects.filter(is_published=True).order_by("sort_order", "title")
        if opts.get("slug"):
            qs = qs.filter(slug__in=opts["slug"])
        slugs = list(qs.values_list("slug", flat=True))  # query before Playwright's event loop starts
        OUT_DIR.mkdir(parents=True, exist_ok=True)

        done = 0
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            for slug in slugs:
                url = f"{base}/workshops/{slug}/brochure/"
                resp = page.goto(url, wait_until="networkidle")
                if resp is None or resp.status != 200:
                    self.stderr.write(f"skip {slug}: HTTP {resp.status if resp else '?'}")
                    continue
                page.emulate_media(media="print")
                out = OUT_DIR / f"{slug}.pdf"
                page.pdf(path=str(out), format="A4", print_background=True, prefer_css_page_size=True)
                done += 1
                self.stdout.write(f"{out.name}  {out.stat().st_size // 1024} KB")
            browser.close()
        self.stdout.write(self.style.SUCCESS(f"{done} brochure(s) written to {OUT_DIR}"))
