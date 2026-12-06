from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def absolute_url(context, url):
    """
    {% absolute_url product.display_image %} -> absolute URL for og:image / JSON-LD.
    Remote and data: URLs are returned unchanged; site-relative paths (e.g. the
    static branded covers) get the current scheme + host.
    """
    url = (url or "").strip()
    if not url or url.startswith(("http://", "https://", "data:")):
        return url
    request = context.get("request")
    if request is None:
        return url
    return request.build_absolute_uri(url if url.startswith("/") else "/" + url)
