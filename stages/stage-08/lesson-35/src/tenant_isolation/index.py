"""Shared local index. Every tenant's records sit in one file."""

import json
from pathlib import Path

INDEX_PATH = Path(__file__).resolve().parents[2] / "data" / "index.json"


def load_index() -> list[dict]:
    return json.loads(INDEX_PATH.read_text())


def score(query: str, record: dict) -> int:
    words = {w.strip(".,").lower() for w in query.split() if w.strip(".,")}
    blob = f"{record['title']} {record['text']}".lower()
    return sum(1 for w in words if w in blob)
