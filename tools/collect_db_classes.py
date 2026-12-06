"""
Write every CSS class used inside admin-entered HTML stored in the database
(product/shop descriptions etc.) to tools/tailwind.safelist.txt, so the prebuilt
Tailwind CSS includes them. Run from the repo root (build_css.* calls it).
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "handmadeprojects.settings")

import django  # noqa: E402

django.setup()
from django.apps import apps  # noqa: E402

CLASS_RE = re.compile(r"""class\s*=\s*["']([^"']+)["']""")
found = set()
for model in apps.get_app_config("mainapp").get_models():
    text_fields = [f.name for f in model._meta.fields if f.get_internal_type() == "TextField"]
    for field in text_fields:
        for value in model.objects.values_list(field, flat=True).iterator():
            if value and "class" in value:
                for match in CLASS_RE.findall(value):
                    found.update(match.split())

out = ROOT / "tools" / "tailwind.safelist.txt"
existing = set(out.read_text(encoding="utf-8").split()) if out.exists() else set()
out.write_text("\n".join(sorted(found | existing)) + "\n", encoding="utf-8")
print(f"safelist: {len(found | existing)} classes -> {out.relative_to(ROOT)}")
