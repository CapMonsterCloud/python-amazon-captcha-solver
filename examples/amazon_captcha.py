"""Parse Amazon's "Type the characters you see" captcha page (unit-tested, no network)."""
from __future__ import annotations

import os
import re
from html.parser import HTMLParser
from urllib.parse import urljoin

DEMO_URL = "https://www.amazon.com/errors/validateCaptcha"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_form, self.action, self.fields, self.image, self.answer_field = False, None, {}, None, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form" and "validatecaptcha" in (a.get("action") or "").lower():
            self.in_form, self.action = True, a["action"]
        elif self.in_form and tag == "input" and a.get("name"):
            if a.get("type") == "hidden":
                self.fields[a["name"]] = a.get("value", "")
            elif a.get("id") == "captchacharacters" or a.get("type") in (None, "text"):
                self.answer_field = a["name"]
        elif self.in_form and tag == "img" and "captcha" in (a.get("src") or "").lower():
            self.image = a["src"]

    def handle_endtag(self, tag):
        if tag == "form":
            self.in_form = False


def is_captcha_page(html: str) -> bool:
    return "validateCaptcha" in html and "captchacharacters" in html


def parse_captcha_page(html: str, page_url: str) -> dict:
    """Return the image URL, form action, hidden fields and the name of the answer input."""
    p = _Parser()
    p.feed(html)
    if not (p.action and p.image):
        raise ValueError("Amazon captcha form not found: the page did not show a captcha")
    return {"image_url": urljoin(page_url, p.image), "action": urljoin(page_url, p.action),
            "fields": p.fields, "answer_field": p.answer_field or "field-keywords"}


def clean_answer(text: str) -> str:
    """Amazon captchas use Latin letters only; uppercase and strip everything else."""
    return re.sub(r"[^A-Z]", "", text.upper())


def require_api_key(env: dict | None = None) -> str:
    key = ((os.environ if env is None else env).get("CAPMONSTER_API_KEY") or "").strip()
    if not key:
        raise SystemExit("CAPMONSTER_API_KEY is not set. Export it first, e.g. export CAPMONSTER_API_KEY=your_key")
    return key
