"""Offline scripted replies. Each case is a list of provider-style results."""

from __future__ import annotations

import json
from pathlib import Path

SAMPLES = Path("samples")


def load_case(name: str) -> list[dict]:
    data = json.loads((SAMPLES / name).read_text(encoding="utf-8"))
    return data["replies"]
