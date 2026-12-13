AI Agents with Python: RAG, Tools and Evaluation — Lesson 25: Choose Chunk Boundaries
Resource: chunk_boundaries.py
Purpose: A runnable Python comparison that displays a fixed boundary, heading locations, a table-content check, and a repeatable chunk-ID check.

from hashlib import sha256
from pathlib import Path
import re

meta = {
    "id": "laptop-access",
    "owner": "IT Help Desk",
    "version": "v3",
    "effective_date": "2026-10-01",
    "classification": "internal",
    "audience": ["staff"],
    "source": "corpus/laptop_access.md",
}

text = Path(meta["source"]).read_text(encoding="utf-8")


def make_chunk(strategy, location, body):
    raw = f"{meta['id']}|{meta['version']}|{strategy}|{location}|{body}"
    chunk_id = f"{meta['id']}:{sha256(raw.encode('utf-8')).hexdigest()}"
    return {
        **meta,
        "chunk_id": chunk_id,
        "strategy": strategy,
        "location": location,
        "text": body,
    }


fixed_chunks = [
    make_chunk(
        "fixed",
        f"chars:{start}-{min(start + 100, len(text))}",
        text[start:start + 100],
    )
    for start in range(0, len(text), 100)
]

sections = [
    part.strip()
    for part in re.split(r"(?=^## )", text, flags=re.MULTILINE)
    if part.strip().startswith("## ")
]
title = text.splitlines()[0]
heading_chunks = []
for section in sections:
    heading = section.splitlines()[0][3:]
    heading_chunks.append(make_chunk("heading", heading, f"{title}\n{section}"))

print("HEADING LOCATIONS", [item["location"] for item in heading_chunks])
print(
    "FIXED BOUNDARY",
    repr(fixed_chunks[0]["text"][-32:]),
    "|",
    repr(fixed_chunks[1]["text"][:32]),
)
print(
    "TABLE PRESERVED",
    "| Portal error | Help-desk draft |" in heading_chunks[-1]["text"],
)
first = heading_chunks[0]
print(
    "REPRODUCIBLE ID",
    first["chunk_id"]
    == make_chunk("heading", first["location"], first["text"])["chunk_id"],
)

# From the project directory, after creating the Markdown file:
# python chunk_boundaries.py


Verified course plan date: 2026-10-23