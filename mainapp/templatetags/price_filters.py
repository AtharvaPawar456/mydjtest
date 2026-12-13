from django import template
from django.contrib.humanize.templatetags.humanize import intcomma

register = template.Library()


@register.filter
def price(value):
    """
    Formats a numeric-looking price string with thousands separators
    (e.g. "15000" -> "15,000"). Passes through unchanged anything that
    isn't a plain number, such as the "*" placeholder these TextFields
    default to.
    """
    if value is None:
        return value
    text = str(value).strip()
    if not text or text == '*':
        return value
    try:
        number = float(text.replace(',', ''))
    except ValueError:
        return value
    if number == int(number):
        return intcomma(int(number))
    return intcomma(number)


@register.filter
def price_display(product):
    """
    PD-18 price rule for a project: the admin's price note wins, then a fixed
    rupee price, then "Ask for a quote" for kit projects, else the free-guide label.
    """
    if product is None:
        return ""
    note = (getattr(product, "price_note", "") or "").strip()
    if note:
        return note
    if getattr(product, "price_value", None) is not None:
        return product.price_label
    if getattr(product, "offering", "guide") == "kit":
        return "Ask for a quote"
    return product.price_label
