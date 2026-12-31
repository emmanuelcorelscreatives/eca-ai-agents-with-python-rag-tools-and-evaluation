"""Redact personal data before it is written to logs or span attributes."""

from __future__ import annotations

import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\+\d{1,3}(?:[ -]?\d{2,4}){2,4}")
CARD_RE = re.compile(r"\b(?:\d[ -]?){13,19}\b")


def sanitize_text(text: str) -> str:
    text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    # Phone numbers are replaced before card numbers, because a long
    # phone number can otherwise look like a card number.
    text = PHONE_RE.sub("[REDACTED_PHONE]", text)
    text = CARD_RE.sub("[REDACTED_CARD]", text)
    return text
