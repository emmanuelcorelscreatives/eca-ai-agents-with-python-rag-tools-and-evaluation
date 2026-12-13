AI Agents with Python: RAG, Tools and Evaluation — Lesson 33: Add Keyword and Hybrid Search
Resource: hybrid_demo.py
Purpose: Runnable synthetic comparison of authorized lexical, vector, and hybrid candidates.

Use this file in your active Python project environment with sentence-transformers installed as a pinned project dependency. The first model load may download model files. Run `python hybrid_demo.py` on Windows, or `python3 hybrid_demo.py` if that is your project’s Python command on macOS or Linux. The `trusted_scopes` value below stands in for the scope supplied by your authenticated server context; do not populate it from question text.

```python
import re
import sqlite3
from collections import defaultdict

from sentence_transformers import SentenceTransformer

# id, scope, product code, authorized source location, passage text
DOCS = [
    (1, "staff", "AX-42", "hardware.md#adapter",
     "AX-42: To request a replacement AX-42 power adapter, file a hardware request."),
    (2, "staff", "", "travel.md#charging",
     "Travel charging equipment: Staff can request a loaner charger for a trip."),
    (3, "staff", "", "approvals.md#delegation",
     "When a manager is away, a delegated approver can approve a hardware request."),
    (4, "staff", "", "devices.md#enrollment",
     "New laptops must complete device enrollment before accessing applications."),
    (5, "engineering", "AX-42", "engineering.md#prototype",
     "AX-42: Engineering prototype return instructions for the test team."),
]

# In the application, derive this from trusted authentication and access rules.
trusted_scopes = frozenset({"staff"})
assert trusted_scopes
eligible = [row for row in DOCS if row[1] in trusted_scopes]
by_id = {row[0]: row for row in DOCS}
CODE_PATTERN = re.compile(r"\b[A-Z]{2}-\d{2}\b")
STOP = {"a", "an", "can", "do", "how", "i", "is", "my", "of",
        "on", "out", "the", "to", "where", "who"}

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE docs (id INTEGER PRIMARY KEY, scope TEXT NOT NULL, "
            "code TEXT NOT NULL, location TEXT NOT NULL, text TEXT NOT NULL)")
con.execute("CREATE VIRTUAL TABLE fts USING fts5(text)")
con.executemany("INSERT INTO docs VALUES (?, ?, ?, ?, ?)", DOCS)
con.executemany("INSERT INTO fts (rowid, text) VALUES (?, ?)",
                [(row[0], row[4]) for row in DOCS])


def lexical_ids(question, limit=3):
    # These placeholders are built from server-derived scopes, not request text.
    marks = ", ".join("?" for _ in trusted_scopes)
    scopes = tuple(sorted(trusted_scopes))
    found = []
    code_match = CODE_PATTERN.search(question)
    if code_match:
        rows = con.execute(
            f"SELECT id FROM docs WHERE scope IN ({marks}) AND code = ? ORDER BY id",
            (*scopes, code_match.group()),
        ).fetchall()
        found.extend(row[0] for row in rows)

    # Construct FTS syntax from plain alphabetic tokens, never raw user syntax.
    without_code = CODE_PATTERN.sub(" ", question)
    words = [word.lower() for word in re.findall(r"[A-Za-z]{3,}", without_code)
             if word.lower() not in STOP]
    if words:
        match_query = " OR ".join(dict.fromkeys(words))
        rows = con.execute(
            f"SELECT d.id FROM fts JOIN docs AS d ON d.id = fts.rowid "
            f"WHERE fts MATCH ? AND d.scope IN ({marks}) "
            "ORDER BY bm25(fts), d.id LIMIT ?",
            (match_query, *scopes, limit),
        ).fetchall()
        found.extend(row[0] for row in rows)
    return list(dict.fromkeys(found))[:limit]


model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
# Small teaching corpus: compute authorized document vectors once in memory.
# In the project index, reuse stored vectors and filter inside vector search.
doc_vectors = model.encode([row[4] for row in eligible],
                           normalize_embeddings=True)


def vector_ids(question, limit=3):
    query_vector = model.encode(question, normalize_embeddings=True)
    scored = [(float(vector @ query_vector), row[0])
              for row, vector in zip(eligible, doc_vectors)]
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [chunk_id for _, chunk_id in scored[:limit]]


def fuse_ids(lexical, vector, limit=3):
    scores = defaultdict(float)
    for ranked_ids in (lexical, vector):
        for position, chunk_id in enumerate(ranked_ids, start=1):
            scores[chunk_id] += 1 / (60 + position)
    return sorted(scores, key=lambda chunk_id: (-scores[chunk_id], chunk_id))[:limit]


for question in (
    "Where do I request an AX-42?",
    "My supervisor is out. Who can sign off?",
):
    lexical = lexical_ids(question)
    vector = vector_ids(question)
    hybrid = fuse_ids(lexical, vector)
    print(f"\nQuestion: {question}")
    for branch, ids in (("lexical", lexical), ("vector", vector),
                        ("hybrid", hybrid)):
        print(f"{branch}: {ids}")
        for chunk_id in ids:
            row = by_id[chunk_id]
            authorized = row[1] in trusted_scopes
            print(f"  {chunk_id} | {row[3]} | eligible={authorized} | {row[4]}")
            assert authorized
```

Source grounding: SQLite documents FTS5 tokenization and BM25 ordering ([sqlite.org](https://sqlite.org/fts5.html?utm_source=openai)); Sentence Transformers documents model loading and encoding ([sbert.net](https://www.sbert.net/?trk=article-ssr-frontend-pulse_little-text-block&utm_source=openai)); the original reciprocal rank fusion paper gives the rank-based formula and constant ([cormack.uwaterloo.ca](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf?utm_source=openai)).

Verified course plan date: 2026-10-23