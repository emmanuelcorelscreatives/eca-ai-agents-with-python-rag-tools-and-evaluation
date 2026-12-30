"""Keep each rule whole and prepend the heading path and source location."""

from pathlib import Path

from doc_chunk.extract import extract_all


def _chunk(block: dict, index: int) -> dict:
    heading = block["heading_path"] or "(none)"
    context = f"{block['source']} | {heading} | {block['location']}"
    return {
        "id": f"chunk-{index:02d}",
        "source": block["source"],
        "heading_path": heading,
        "location": block["location"],
        "kind": block["kind"],
        "text": block["text"],
        "context": context,
        "contextual_text": f"{context}\n{block['text']}",
    }


def chunk_blocks(blocks: list[dict]) -> list[dict]:
    chunks = []
    for block in blocks:
        if block["kind"] == "heading":
            continue
        chunks.append(_chunk(block, len(chunks) + 1))
    return chunks


def chunk_all(folder: Path = Path("sources")) -> list[dict]:
    return chunk_blocks(extract_all(folder))


def rule_is_whole(chunks: list[dict], sentence: str) -> bool:
    return any(sentence in chunk["text"] for chunk in chunks)
