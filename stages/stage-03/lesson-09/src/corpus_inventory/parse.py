"""Read the metadata header at the top of each corpus document."""

from pathlib import Path

CORPUS = Path("corpus")
REQUIRED = ("doc_id", "title", "version", "effective_date", "status", "access")


def parse_document(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    meta = {"file": path.name}
    if not text.startswith("---"):
        meta["body"] = text
        return meta
    parts = text.split("---", 2)
    header = parts[1]
    meta["body"] = parts[2].strip() if len(parts) > 2 else ""
    for line in header.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    return meta


def load_corpus(folder: Path = CORPUS) -> list[dict]:
    return [parse_document(path) for path in sorted(folder.glob("*.md"))]
