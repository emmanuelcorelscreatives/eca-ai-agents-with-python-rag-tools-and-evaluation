"""Span-level citations tied to retrieved chunk IDs.

Lesson 17 retrieved laptop-loaner for the contractor question.
This lesson formats the answer so every claim points at an exact span
inside a retrieved chunk.

A citation looks like [chunk_id:start-end].
start is inclusive and end is exclusive, counted in characters of that
chunk's text. The quoted span must equal text[start:end].

The generator in this lab is deterministic. It does not call a language
model. A production system would send the grounded prompt to a model,
then still parse and check the citation before showing the answer.
Lesson 19 adds a verifier that rejects a citation whose span does not
support the claim.
"""

from __future__ import annotations

import re

from grounded.rewrite import EXPECTED, ORIGINAL, multi_query
from grounded.bm25 import load_chunks

CITATION_RE = re.compile(r"^\[([a-z0-9-]+):(\d+)-(\d+)\]$")
CHUNK_ONLY_RE = re.compile(r"^\[([a-z0-9-]+)\]$")

UNGROUNDED_ANSWER = "Yes, a contractor can borrow a spare computer from the help desk."


def retrieved_context(role: str = "contractor", top: int = 5) -> list[dict]:
    chunks = load_chunks()
    lookup = {chunk["chunk_id"]: chunk for chunk in chunks}
    _runs, fused = multi_query(role)
    context = []
    for rank, hit in enumerate(fused[:top], 1):
        chunk = lookup[hit["chunk_id"]]
        text = chunk["text"]
        context.append({
            "rank": rank,
            "chunk_id": chunk["chunk_id"],
            "text": text,
            "chars": len(text),
            "rrf": hit["rrf"],
        })
    return context


def span_of(chunk_id: str, start: int, end: int, context: list[dict]) -> str:
    for row in context:
        if row["chunk_id"] == chunk_id:
            return row["text"][start:end]
    raise KeyError(chunk_id)


def format_citation(chunk_id: str, start: int, end: int) -> str:
    return f"[{chunk_id}:{start}-{end}]"


def grounded_answer(context: list[dict] | None = None) -> dict:
    context = retrieved_context() if context is None else context
    row = next(item for item in context if item["chunk_id"] == EXPECTED)
    start, end = 0, len(row["text"])
    span = row["text"][start:end]
    return {
        "answer": span,
        "citation": format_citation(EXPECTED, start, end),
        "span": span,
        "chunk_id": EXPECTED,
        "start": start,
        "end": end,
    }


def ungrounded_answer() -> dict:
    return {
        "answer": UNGROUNDED_ANSWER,
        "citation": "none",
        "span": "none",
    }


def parse_citation(citation: str) -> tuple[str, int, int] | None:
    match = CITATION_RE.match(citation.strip())
    if not match:
        return None
    return match.group(1), int(match.group(2)), int(match.group(3))


def check_answer(answer: str, citation: str, span: str, context: list[dict]) -> dict:
    retrieved_ids = [row["chunk_id"] for row in context]
    result = {
        "answer": answer,
        "citation": citation,
        "span": span,
        "checks": [],
        "status": "rejected",
        "reason": "",
    }

    if citation.strip() in {"", "none"}:
        result["checks"].append("CHECK 1 citation: missing")
        result["reason"] = "ungrounded answer, no citation"
        return result
    result["checks"].append("CHECK 1 citation: present")

    if CHUNK_ONLY_RE.match(citation.strip()):
        result["checks"].append("CHECK 2 span offsets: missing, citation names a chunk only")
        result["reason"] = "chunk-level citation has no span offsets"
        return result

    parsed = parse_citation(citation)
    if parsed is None:
        result["checks"].append("CHECK 2 span offsets: citation is not [chunk_id:start-end]")
        result["reason"] = "citation format is invalid"
        return result
    chunk_id, start, end = parsed
    result["checks"].append(f"CHECK 2 span offsets: start={start} end={end}")

    if chunk_id not in retrieved_ids:
        result["checks"].append(f"CHECK 3 retrieved chunk: {chunk_id} is not in the retrieved context")
        result["reason"] = "citation points at a chunk that was not retrieved"
        return result
    result["checks"].append(f"CHECK 3 retrieved chunk: {chunk_id} is in the retrieved context")

    row = next(item for item in context if item["chunk_id"] == chunk_id)
    text = row["text"]
    if not (0 <= start < end <= len(text)):
        result["checks"].append(f"CHECK 4 offsets: {start}-{end} is outside 0-{len(text)}")
        result["reason"] = "span offsets are outside the chunk"
        return result
    exact = text[start:end]
    if exact != span:
        result["checks"].append("CHECK 4 exact span: quoted span does not equal the chunk text at those offsets")
        result["checks"].append(f"  chunk text[{start}:{end}]: {exact}")
        result["reason"] = "quoted span does not match the cited offsets"
        return result
    result["checks"].append("CHECK 4 exact span: quoted span equals the chunk text at those offsets")

    if answer.strip() != span.strip():
        result["checks"].append("CHECK 5 support: answer is not the cited span")
        result["reason"] = "answer is not supported by the cited span"
        return result
    result["checks"].append("CHECK 5 support: answer equals the cited span")
    result["status"] = "grounded"
    result["reason"] = "citation points at an exact span in a retrieved chunk"
    return result


def prompt_lines() -> list[str]:
    return [
        "Answer the question using only the retrieved chunks.",
        "Write the answer in this format:",
        "ANSWER: <one sentence copied from a retrieved chunk>",
        "CITATION: [<chunk_id>:<start>-<end>]",
        "SPAN: <the exact characters from that chunk between start and end>",
        "",
        "Rules:",
        "1. chunk_id must be one of the retrieved chunk ids.",
        "2. start and end are character offsets into that chunk text. end is exclusive.",
        "3. SPAN must equal the chunk text from start up to, but not including, end.",
        "4. ANSWER must equal SPAN. Do not add a claim the span does not state.",
        "5. If no retrieved span supports an answer, do not invent one.",
    ]
