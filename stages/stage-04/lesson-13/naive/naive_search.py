"""Failure-first search: rank chunks by exact shared words and ignore meaning."""

import json
import re
from pathlib import Path

CHUNKS = Path("chunks/chunks.json")
QUERY = "How can I work from home?"


def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def main() -> None:
    chunks = json.loads(CHUNKS.read_text(encoding="utf-8"))
    query_words = tokens(QUERY)
    print(f"query: {QUERY}")
    scored = []
    for chunk in chunks:
        shared = sorted(query_words & tokens(chunk["text"]))
        scored.append((len(shared), chunk["chunk_id"], shared))
    scored.sort(key=lambda row: (-row[0], row[1]))
    for score, chunk_id, shared in scored:
        shown = ", ".join(shared) if shared else "none"
        print(f"NAIVE {chunk_id} | shared words={score} | {shown}")
    best = scored[0]
    if best[0] == 0:
        print("NAIVE RESULT: no chunk shares a word with the query, so keyword search misses the VPN remote-access rule")
    else:
        print(f"NAIVE RESULT: top chunk is {best[1]}")


if __name__ == "__main__":
    main()
