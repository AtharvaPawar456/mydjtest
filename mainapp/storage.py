"""
Static-file storage used when `collectstatic` did not run in the build (Task 27).

The hashed-manifest storage (site.<hash>.css) needs collectstatic. Without it
the site falls back to plain files, which used to mean short browser caching,
so CSS/JS were downloaded again and again from Render. This storage keeps the
plain files but adds ?v=<content hash> to every URL, so each URL changes when
the file changes. That makes a one-year "immutable" cache safe (see
`static_cache_headers` in settings).

Fonts are not versioned here: they are referenced from inside the CSS by a
plain url(), and a preload link must request exactly the same URL. Font files
are rarely changed; the Font Awesome subset gets its own ?v= from
tools/build_icons.py.
"""
import hashlib
import os
from functools import lru_cache

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import StaticFilesStorage

UNVERSIONED_EXTS = (".woff2", ".woff")


@lru_cache(maxsize=512)
def _hash(path: str, mtime: float) -> str:
    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()[:12]


def content_version(name: str) -> str:
    path = finders.find(name)
    if not path:
        return ""
    # mtime in the cache key: an edited file (dev server) gets a new version.
    return _hash(path, os.path.getmtime(path))


class VersionedStaticFilesStorage(StaticFilesStorage):
    def url(self, name):
        url = super().url(name)
        if not name or name.lower().endswith(UNVERSIONED_EXTS) or "?" in url:
            return url
        version = content_version(name)
        return f"{url}?v={version}" if version else url
