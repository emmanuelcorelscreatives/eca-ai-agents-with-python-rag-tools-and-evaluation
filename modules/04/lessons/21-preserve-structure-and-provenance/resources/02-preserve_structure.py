AI Agents with Python: RAG, Tools and Evaluation — Lesson 21: Preserve Structure and Provenance
Resource: preserve_structure.py
Purpose: Runnable Python example that carries headings and source line ranges into extracted passage records.

import json
import re
from pathlib import Path

record = {
    "document_id": "remote-access-guide",
    "title": "Remote Access Guide",
    "source_location": "docs/remote-access.md",
}

root = Path(__file__).resolve().parent
path = root / record["source_location"]
lines = path.read_text(encoding="utf-8").splitlines()
heading_re = re.compile(r"^(#{1,6})[ \t]+(.+?)\s*$")

headings = []
items = []
buffer = []
start = None


def emit(end_line):
    if not buffer:
        return
    items.append({
        "document_id": record["document_id"],
        "title": record["title"],
        "heading_path": [name for _, name in headings],
        "section": headings[-1][1] if headings else None,
        "source_location": record["source_location"],
        "line_start": start,
        "line_end": end_line,
        "text": " ".join(buffer),
    })
    buffer.clear()


for line_number, line in enumerate(lines, start=1):
    match = heading_re.match(line)
    if match:
        emit(line_number - 1)
        level = len(match.group(1))
        headings = [(depth, name) for depth, name in headings if depth < level]
        headings.append((level, match.group(2).strip()))
    elif not line.strip():
        emit(line_number - 1)
    else:
        if not buffer:
            start = line_number
        buffer.append(line.strip())

emit(len(lines))
print(json.dumps(items, indent=2))


Verified course plan date: 2026-10-23