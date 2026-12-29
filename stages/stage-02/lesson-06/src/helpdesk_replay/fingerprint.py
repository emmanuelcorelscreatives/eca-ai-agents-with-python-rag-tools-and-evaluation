"""Stable request keys for replay fixtures.

A fixture is looked up by what was asked, not by when it was asked.
The key ignores the clock, the process id, and surrounding whitespace,
so the same prompt always finds the same recorded answer.
"""

from __future__ import annotations

import hashlib
import json


def normalize_prompt(prompt: str) -> str:
    """Collapse whitespace so harmless spacing does not create a new key."""
    return " ".join(prompt.split())


def request_key(prompt: str, model: str) -> str:
    """Return a short stable key for one prompt and one pinned model."""
    payload = json.dumps(
        {"model": model, "prompt": normalize_prompt(prompt)},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
