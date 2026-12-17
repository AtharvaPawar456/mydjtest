"""
Copy site images/PDFs into the hmp_assets checkout and rewrite the manifest (Task 27).

    python manage.py sync_remote_assets              # copy new local files, rebuild manifest
    python manage.py sync_remote_assets --prune-local  # ...and delete the local copies

Files under REMOTE_DIRS in mainapp/static are copied to
<hmp_assets>/assets/site/<same path>. The manifest (mainapp/remote_assets.json)
then lists every file found there, so pages link to GitHub instead of Render.
Commit + push hmp_assets *before* deploying the manifest, or the links 404.
"""
import json
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from mainapp import remote_assets as ra

STATIC_ROOT_DIR = Path(settings.BASE_DIR) / "mainapp" / "static"


class Command(BaseCommand):
    help = "Copy site images/PDFs to the hmp_assets checkout and rebuild remote_assets.json."

    def add_arguments(self, parser):
        parser.add_argument("--prune-local", action="store_true",
                            help="Delete local copies once they are in hmp_assets.")

    def handle(self, *args, **opts):
        site = ra.site_dir()
        if not ra.hmp_assets_dir().is_dir():
            raise CommandError(f"hmp_assets checkout not found at {ra.hmp_assets_dir()} (set HMP_ASSETS_DIR).")
        copied = pruned = 0
        for top in ra.REMOTE_DIRS:
            local_top = STATIC_ROOT_DIR / top
            if not local_top.is_dir():
                continue
            for src in sorted(p for p in local_top.rglob("*") if p.is_file()):
                rel = src.relative_to(STATIC_ROOT_DIR).as_posix()
                dst = site / rel
                if not dst.exists() or dst.read_bytes() != src.read_bytes():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    copied += 1
                if opts["prune_local"]:
                    src.unlink()
                    pruned += 1
        paths = sorted(
            p.relative_to(site).as_posix()
            for top in ra.REMOTE_DIRS
            if (site / top).is_dir()
            for p in (site / top).rglob("*")
            if p.is_file()
        )
        ra.MANIFEST.write_text(json.dumps(paths, indent=0) + "\n", encoding="utf-8")
        ra.reload()
        self.stdout.write(f"{copied} copied, {pruned} local copies removed, {len(paths)} files in manifest.")
