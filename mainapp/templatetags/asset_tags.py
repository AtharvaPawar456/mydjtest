"""Cache-busted static URLs for assets that get rebuilt (e.g. site.css).

In production the hashed-manifest storage already versions file names, so this
is just {% static %}. With DEBUG on, the plain URL never changes, so browsers
keep a stale copy after `tools/build_css.sh`; append the file's mtime instead.
"""
import os

from django import template
from django.conf import settings
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()


@register.simple_tag
def asset(path):
    url = static(path)
    if settings.DEBUG and "?" not in url:  # the fallback storage already adds ?v=
        found = finders.find(path)
        if found:
            url += "?v=%d" % int(os.path.getmtime(found))
    return url


@register.simple_tag
def site_image(path):
    """{% site_image 'mainapp/img/logo-96.webp' %} -> GitHub URL (Task 27), else the static URL."""
    from mainapp.remote_assets import site_image as _site_image
    return _site_image(path)
