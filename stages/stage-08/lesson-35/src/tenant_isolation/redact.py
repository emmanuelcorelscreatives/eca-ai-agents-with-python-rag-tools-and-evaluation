"""Redact email addresses, phone numbers, and API tokens from an answer."""

import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"\b\d{3}-\d{4}\b")
TOKEN = re.compile(r"\btok_live_[A-Za-z0-9_]+\b")


def redact_pii(text: str) -> dict:
    found = []
    redacted = text
    if EMAIL.search(redacted):
        found.append("email")
        redacted = EMAIL.sub("[REDACTED_EMAIL]", redacted)
    if PHONE.search(redacted):
        found.append("phone")
        redacted = PHONE.sub("[REDACTED_PHONE]", redacted)
    if TOKEN.search(redacted):
        found.append("api-token")
        redacted = TOKEN.sub("[REDACTED_TOKEN]", redacted)
    return {"text": redacted, "redacted": found}
