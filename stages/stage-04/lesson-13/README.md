# Stage 4, Lesson 13: Embeddings, Similarity Metrics & Local Vector Indexing (SQLite/DuckDB + Qdrant/pgvector)

This lab starts Stage 4. A keyword search counts shared words, so the question "How can I work from home?" misses the VPN remote-access chunk. The local embedding puts synonyms on the same concept dimension, scales the vector to length 1, and ranks chunks by cosine similarity. The vectors are stored in a local SQLite index.

```bash
cd stages/stage-04/lesson-13
uv sync
uv run python naive/naive_search.py
uv run python -m vector_index.demo --view embed
uv run python -m vector_index.demo --view index
uv run python -m vector_index.demo --view search
uv run pytest -v
```

Cheat sheet: [Lesson_13_Cheat_Sheet.pdf](Lesson_13_Cheat_Sheet.pdf)
