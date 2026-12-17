"""Task 15 — page-load infrastructure (prebuilt CSS, fonts, gzip, env settings)."""
import os
import subprocess
import sys
from pathlib import Path

from django.conf import settings
from django.test import TestCase

BASE_DIR = Path(settings.BASE_DIR)


class PrebuiltAssetsTests(TestCase):
    def setUp(self):
        self.html = self.client.get("/").content.decode()

    def test_no_tailwind_cdn_compiler(self):
        self.assertNotIn("cdn.tailwindcss.com", self.html)
        self.assertNotIn("tailwind.config", self.html)

    def test_prebuilt_css_is_linked(self):
        # ?v=<content hash> when collectstatic didn't run (Task 27).
        self.assertRegex(self.html, r'href="/static/mainapp/css/site\.css\?v=[0-9a-f]{12}"')
        css = BASE_DIR / "mainapp/static/mainapp/css/site.css"
        self.assertTrue(css.exists())
        content = css.read_text(encoding="utf-8")
        # Spot-check the config carried over: brand palette + class-based dark mode.
        self.assertIn(".bg-brand-600", content)
        self.assertIn(".dark\\:bg-slate-900", content)
        self.assertIn(":is(.dark ", content)

    def test_fonts_self_hosted_and_icons_non_blocking(self):
        self.assertNotIn("fonts.googleapis.com", self.html)
        self.assertIn("mainapp/fonts/inter-latin-var.woff2", self.html)
        self.assertTrue((BASE_DIR / "mainapp/static/mainapp/fonts/inter-latin-var.woff2").exists())
        self.assertRegex(self.html, r'fa-subset\.css\?v=[0-9a-f]{12}" media="print" onload="this.media=\'all\'"')

    def test_logo_and_favicon_are_on_github(self):
        # Task 27: served from hmp_assets on GitHub, not from Render.
        site = "https://raw.githubusercontent.com/AtharvaPawar456/hmp_assets/refs/heads/main/assets/site/"
        self.assertNotIn("atharvapawar456.github.io/HandMadeProjects/static/your-logo.png", self.html)
        self.assertIn(site + "mainapp/img/favicon.ico", self.html)
        self.assertIn(site + "mainapp/img/logo-96.webp", self.html)
        self.assertNotIn("/static/mainapp/img/", self.html)
        # OG image must be an absolute URL.
        self.assertIn(f'content="{site}mainapp/img/logo-512.png"', self.html)


class GzipTests(TestCase):
    def test_html_is_gzipped_when_accepted(self):
        response = self.client.get("/", HTTP_ACCEPT_ENCODING="gzip")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get("Content-Encoding"), "gzip")

    def test_not_gzipped_without_accept_encoding(self):
        response = self.client.get("/")
        self.assertIsNone(response.get("Content-Encoding"))


def _settings_in_subprocess(env_overrides):
    """Import settings in a fresh interpreter with the given env, return key values."""
    env = {k: v for k, v in os.environ.items() if k not in ("RENDER", "DEBUG", "SECRET_KEY", "ALLOWED_HOSTS")}
    env.update(env_overrides)
    code = (
        "import handmadeprojects.settings as s;"
        "print(s.DEBUG);print(','.join(s.ALLOWED_HOSTS));print(s.SECRET_KEY)"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], cwd=BASE_DIR, env=env,
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    return out[0] == "True", out[1].split(","), out[2]


class EnvSettingsTests(TestCase):
    def test_local_defaults_keep_dev_working(self):
        debug, hosts, _ = _settings_in_subprocess({})
        self.assertTrue(debug)
        self.assertIn("*", hosts)

    def test_render_defaults_are_production_safe(self):
        debug, hosts, key = _settings_in_subprocess({"RENDER": "true", "SECRET_KEY": "prod-key-xyz"})
        self.assertFalse(debug)
        self.assertNotIn("*", hosts)
        self.assertIn("mydjtest.onrender.com", hosts)
        self.assertEqual(key, "prod-key-xyz")

    def test_env_overrides(self):
        debug, hosts, _ = _settings_in_subprocess({"RENDER": "true", "DEBUG": "true", "ALLOWED_HOSTS": "a.com, b.com"})
        self.assertTrue(debug)
        self.assertIn("a.com", hosts)
        self.assertIn("b.com", hosts)

    def test_gzip_middleware_wraps_whitenoise(self):
        # Task 27: above WhiteNoise, so static files are gzipped when collectstatic didn't run.
        mw = settings.MIDDLEWARE
        self.assertIn("django.middleware.gzip.GZipMiddleware", mw)
        self.assertLess(
            mw.index("django.middleware.gzip.GZipMiddleware"),
            mw.index("whitenoise.middleware.WhiteNoiseMiddleware"),
        )


class BuiltCssContentTests(TestCase):
    """The prebuilt CSS must keep the layout-shift guards and every brand shade
    the templates use (dark-mode text relies on brand-300/400)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from pathlib import Path
        from django.conf import settings
        cls.css = (Path(settings.BASE_DIR) / "mainapp/static/mainapp/css/site.css").read_text(encoding="utf-8")

    def test_brand_shades_used_in_templates_exist(self):
        for shade in ("text-brand-300", "text-brand-400", "bg-brand-600", "text-brand-700"):
            self.assertIn(shade, self.css, shade)

    def test_layout_shift_guards_present(self):
        self.assertIn("Inter Fallback", self.css)
        self.assertIn("size-adjust", self.css)
        self.assertIn("min-height:100vh", self.css.replace(" ", ""))
        self.assertIn("aspect-ratio:4/3", self.css.replace(" ", ""))
