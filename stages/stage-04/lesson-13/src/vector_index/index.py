"""Store chunk vectors in a local SQLite index and search them by cosine similarity."""

import json
import sqlite3
from pathlib import Path

from vector_index.embed import cosine, embed

CHUNKS = Path("chunks/chunks.json")
DB = Path("out/vectors.sqlite")


def load_chunks(path: Path = CHUNKS) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_index(db_path: Path = DB, chunks_path: Path = CHUNKS) -> int:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute(
        """CREATE TABLE vectors (
            chunk_id TEXT PRIMARY KEY,
            source TEXT NOT NULL,
            text TEXT NOT NULL,
            embedding TEXT NOT NULL
        )"""
    )
    rows = []
    for chunk in sorted(load_chunks(chunks_path), key=lambda item: item["chunk_id"]):
        vector = embed(chunk["text"])
        rows.append((chunk["chunk_id"], chunk["source"], chunk["text"], json.dumps(vector)))
    conn.executemany("INSERT INTO vectors VALUES (?, ?, ?, ?)", rows)
    conn.commit()
    count = conn.execute("SELECT COUNT(*) FROM vectors").fetchone()[0]
    conn.close()
    return count


def search(query: str, db_path: Path = DB, limit: int = 3) -> list[dict]:
    query_vector = embed(query)
    conn = sqlite3.connect(db_path)
    rows = conn.execute("SELECT chunk_id, source, text, embedding FROM vectors ORDER BY chunk_id").fetchall()
    conn.close()
    scored = []
    for chunk_id, source, text, embedding in rows:
        score = cosine(query_vector, json.loads(embedding))
        scored.append({
            "chunk_id": chunk_id,
            "source": source,
            "text": text,
            "cosine": score,
        })
    scored.sort(key=lambda item: (-item["cosine"], item["chunk_id"]))
    return scored[:limit]
