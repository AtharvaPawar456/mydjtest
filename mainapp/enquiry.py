"""
One WhatsApp message builder for every item on the site (Task 22, EN-01).

Every "Ask on WhatsApp" button builds its pre-filled text here so the message
always names the item, its link, who it is for and where the visitor clicked.

    whatsapp_url(kind="project", title="Smart Bin", url="https://…", audience="College")
    whatsapp_links(...)  -> [{display, tel, whatsapp_url, label}, …] (primary + alternate)
"""
from __future__ import annotations

from urllib.parse import quote

from django.conf import settings

# Intro line per item kind; {title} is the item name.
INTROS = {
    "project": "I'm interested in this project:",
    "customise": "I want this project with some changes:",
    "workshop": "I'd like to book this workshop for our institution:",
    "internship": "I'd like to apply for this internship:",
    "accessory": "I'd like to order this component:",
    "aicontent": "I'm interested in this AI content service:",
    "shop": "I found this shop on HandMadeProjects:",
    "service": "I'd like to know more about:",
    "list": "Sharing this list from HandMadeProjects:",
    "general": "I have a query.",
}

# Hindi / Marathi variants used by the language toggle (GS-07). Only the
# fixed lines are translated; item names and links stay as they are.
INTROS_I18N = {
    "hi": {
        "greeting": "नमस्ते HandMadeProjects,",
        "project": "मुझे इस प्रोजेक्ट में रुचि है:",
        "customise": "मुझे यह प्रोजेक्ट कुछ बदलावों के साथ चाहिए:",
        "workshop": "मैं हमारे संस्थान के लिए यह वर्कशॉप बुक करना चाहता/चाहती हूँ:",
        "internship": "मैं इस इंटर्नशिप के लिए आवेदन करना चाहता/चाहती हूँ:",
        "accessory": "मैं यह कंपोनेंट ऑर्डर करना चाहता/चाहती हूँ:",
        "aicontent": "मुझे इस AI कंटेंट सेवा में रुचि है:",
        "shop": "मुझे यह दुकान HandMadeProjects पर मिली:",
        "service": "मैं इसके बारे में और जानना चाहता/चाहती हूँ:",
        "list": "HandMadeProjects से यह सूची शेयर कर रहा/रही हूँ:",
        "general": "मेरा एक सवाल है।",
        "for": "किसके लिए",
        "changes": "बदलाव",
    },
    "mr": {
        "greeting": "नमस्कार HandMadeProjects,",
        "project": "मला या प्रोजेक्टमध्ये रस आहे:",
        "customise": "मला हा प्रोजेक्ट काही बदलांसह हवा आहे:",
        "workshop": "आमच्या संस्थेसाठी ही कार्यशाळा बुक करायची आहे:",
        "internship": "मला या इंटर्नशिपसाठी अर्ज करायचा आहे:",
        "accessory": "मला हा कंपोनंट ऑर्डर करायचा आहे:",
        "aicontent": "मला या AI कंटेंट सेवेत रस आहे:",
        "shop": "मला हे दुकान HandMadeProjects वर सापडले:",
        "service": "मला याबद्दल अधिक माहिती हवी आहे:",
        "list": "HandMadeProjects वरून ही यादी शेअर करत आहे:",
        "general": "माझा एक प्रश्न आहे.",
        "for": "कोणासाठी",
        "changes": "बदल",
    },
}

GREETING = "Hi HandMadeProjects,"


def build_message(kind: str = "general", title: str = "", url: str = "", audience: str = "",
                  extra: str = "", source: str = "", lang: str = "en") -> str:
    """Plain-text WhatsApp message. `source` is a short page tag (EN-07), e.g. 'project-page'."""
    tr = INTROS_I18N.get(lang, {})
    lines = [tr.get("greeting", GREETING), ""]
    lines.append(tr.get(kind) or INTROS.get(kind) or INTROS["general"])
    if title:
        lines += ["", title]
    if url:
        lines.append(url)
    if audience:
        lines += ["", f"{tr.get('for', 'For')}: {audience}"]
    if kind == "customise":
        lines += ["", f"{tr.get('changes', 'Changes')}: "]
    if extra:
        lines += ["", extra]
    if source:
        lines += ["", f"(via {source})"]
    return "\n".join(lines).strip() + ("\n" if kind == "customise" else "")


def whatsapp_url(number: str | None = None, **kwargs) -> str:
    number = number or settings.CONTACT_WHATSAPP_NUMBER
    return f"https://wa.me/{number}?text={quote(build_message(**kwargs))}"


def whatsapp_links(**kwargs) -> list[dict]:
    """Primary + alternate contact dicts (same shape as contact_numbers in templates)."""
    return [
        {
            "display": settings.CONTACT_PHONE_DISPLAY,
            "tel": settings.CONTACT_PHONE_TEL,
            "whatsapp_url": whatsapp_url(settings.CONTACT_WHATSAPP_NUMBER, **kwargs),
            "label": "Primary",
        },
        {
            "display": settings.CONTACT_PHONE_ALT_DISPLAY,
            "tel": settings.CONTACT_PHONE_ALT_TEL,
            "whatsapp_url": whatsapp_url(settings.CONTACT_WHATSAPP_ALT_NUMBER, **kwargs),
            "label": "Alternate",
        },
    ]


def whatsapp_messages_i18n(**kwargs) -> dict:
    """{'en': text, 'hi': text, 'mr': text} for the language toggle to swap hrefs client-side."""
    return {lang: build_message(lang=lang, **kwargs) for lang in ("en", "hi", "mr")}
