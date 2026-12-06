"""
SEO text helpers (Task 18).

- smart_case(text): title-cases a name but keeps engineering acronyms right
  ("lemon battery lighting an led" -> "Lemon Battery Lighting an LED").
- seo_title(raw, page=None): one rule for every <title>: at most 60 chars,
  trimmed at a word boundary, " | HandMadeProjects" kept only when it fits,
  " – Page N" added for paginated listings.
- seo_description(raw, pad=""): 120–155 chars; short text is padded with
  context, long text trimmed at a word boundary with "…".
"""
from __future__ import annotations

import re
from html import unescape

from django.utils.html import strip_tags

BRAND = "HandMadeProjects"
SEP = " | "
TITLE_MAX = 60
DESC_MIN = 120
DESC_MAX = 155

# Canonical spellings (lower-case key -> display form).
ACRONYMS = {
    w.lower(): w
    for w in (
        "LED LEDs IoT IIoT AI ML DL DC AC MPPT PCB PCBs ESP32 ESP8266 RFID NFC GPS GSM GPRS BMS EV EVs "
        "PWM LLC IR UV RF ML AI/ML GenAI RAG UI UX API APIs OLED LCD TFT PLC SCADA ECG EEG EMG MQTT BLE "
        "CNC CAD CAM 3D 2D NLP SaaS LoRa LoRaWAN Wi-Fi WiFi HTTP REST JSON SQL NoSQL CSS HTML JS PHP AWS "
        "GCP ML-based AI-based AI-powered IoT-based IoT-enabled AI-driven OCR CV YOLO CNN LSTM GAN LLM LLMs "
        "SMS OTP QR USB UART SPI I2C ADC DAC MOSFET IGBT BLDC PID PV HVAC CCTV PIR DHT11 DHT22 HC-SR04 "
        "NodeMCU Arduino Raspberry Pi STM32 MATLAB Simulink Proteus Multisim KiCad ANSYS SolidWorks "
        "Django Flask React Python Blynk ThingSpeak Firebase OpenCV TensorFlow TinyML GSM/GPRS DC-DC "
        "AC-DC DC-AC FFT VFD SMPS UPS ATM POS CRM ERP HR B2B 2FA eBike e-Bike"
    ).split()
}
SMALL_WORDS = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "nor",
               "of", "on", "or", "per", "the", "to", "via", "vs", "with"}

_WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9+#./']*")


def _fix_token(tok: str, first: bool) -> str:
    low = tok.lower()
    if low in ACRONYMS:
        return ACRONYMS[low]
    # Hyphenated compounds: fix each side ("iot-based" -> "IoT-Based", "dc-dc" -> "DC-DC").
    if "-" in tok:
        parts = tok.split("-")
        if all(p for p in parts):
            return "-".join(_fix_token(p, first and i == 0) for i, p in enumerate(parts))
    if "/" in tok and all(tok.split("/")):
        return "/".join(_fix_token(p, first and i == 0) for i, p in enumerate(tok.split("/")))
    if not first and low in SMALL_WORDS:
        return low
    # Keep deliberate mixed case (e.g. "iPhone", "ThingSpeak") as typed.
    if tok[1:] != tok[1:].lower() and tok[1:] != tok[1:].upper():
        return tok
    return tok[:1].upper() + tok[1:].lower()


def smart_case(text) -> str:
    """Title-case with acronyms and small words handled."""
    text = " ".join(str(text or "").split())
    out, last = [], 0
    for i, m in enumerate(_WORD_RE.finditer(text)):
        out.append(text[last:m.start()])
        out.append(_fix_token(m.group(0), first=(i == 0)))
        last = m.end()
    out.append(text[last:])
    return "".join(out)


def fix_acronyms(text) -> str:
    """Only correct known acronyms, leave all other words as written."""
    def repl(m):
        tok = m.group(0)
        low = tok.lower()
        if low in ACRONYMS:
            return ACRONYMS[low]
        if "-" in tok and all(tok.split("-")):
            return "-".join(ACRONYMS.get(p.lower(), p) for p in tok.split("-"))
        return tok
    return _WORD_RE.sub(repl, str(text or ""))


def _clean(raw) -> str:
    return " ".join(unescape(strip_tags(str(raw or ""))).split())


def _trim_words(text: str, limit: int, ellipsis: str = "") -> str:
    if len(text) <= limit:
        return text
    cut = text[: max(0, limit - len(ellipsis))]
    if " " in cut:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip(" ,;:–—-|·") + ellipsis


def seo_title(raw, page=None) -> str:
    """Normalise any page title to ≤ 60 chars with the brand when it fits."""
    text = fix_acronyms(_clean(raw))
    # Split off any brand mention so it is appended exactly once, at the end.
    parts = [p.strip() for p in re.split(r"\s+[|]\s+", text) if p.strip()]
    parts = [p for p in parts if p.lower() not in (BRAND.lower(), "handmadeproject", "hmp")]
    if not parts:
        parts = [BRAND]
    suffix = ""
    try:
        page_n = int(page or 0)
    except (TypeError, ValueError):
        page_n = 0
    if page_n > 1:
        suffix = f" – Page {page_n}"
    brand_tail = SEP + BRAND
    if parts == [BRAND]:
        return BRAND + suffix
    # Drop secondary segments ("| Step-by-Step Guide") before dropping the brand.
    while len(parts) > 1 and len(SEP.join(parts) + suffix + brand_tail) > TITLE_MAX:
        parts.pop()
    core = SEP.join(parts)
    if len(core + suffix + brand_tail) <= TITLE_MAX:
        return core + suffix + brand_tail
    return _trim_words(core, TITLE_MAX - len(suffix)) + suffix


def seo_description(raw, pad: str = "") -> str:
    """120–155 chars: pad short text with context, trim long text at a word."""
    text = fix_acronyms(_clean(raw))
    pad = _clean(pad)
    if len(text) < DESC_MIN and pad:
        joiner = " " if text.endswith((".", "!", "?")) or not text else ". "
        text = (text + joiner + pad).strip()
    for generic in ("Step-by-step guides with components, code and mentoring "
                    "from HandMadeProjects.",
                    "Free for college and school students, with 1:1 help when you get stuck."):
        if len(text) >= DESC_MIN:
            break
        joiner = " " if text.endswith((".", "!", "?")) or not text else ". "
        text = (text + joiner + generic).strip()
    if len(text) > DESC_MAX:
        text = _trim_words(text, DESC_MAX, "…")
    return text
