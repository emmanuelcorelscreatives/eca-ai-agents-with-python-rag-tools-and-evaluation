# Stage 4 mini-challenge solution

From `stages/stage-04/lesson-17`:

```bash
uv run python - << 'PY'
from rewrite.rewrite import retrieve
from rewrite.bm25 import load_chunks, tokenize
from rewrite.access import allowed_for_role

query = "Why is my printout stuck?"
chunks, eligible, boosted = retrieve(query, "contractor")
ids = [hit["chunk_id"] for hit in boosted]
print("original:", ids)
print("printer-queue present:", "printer-queue" in ids)

by_id = {chunk["chunk_id"]: chunk for chunk in load_chunks()}
stop = {"a", "an", "the", "to", "of", "for", "on", "in", "is", "are", "do", "does", "can", "my", "why"}
shared = sorted(({w for w in tokenize(query) if w not in stop}) & ({w for w in tokenize(by_id["printer-queue"]["text"]) if w not in stop}))
print("in corpus:", "printer-queue" in by_id)
print("eligible:", "printer-queue" in {c["chunk_id"] for c in allowed_for_role(chunks, "contractor")})
print("shared content terms:", shared or "none")

rewritten = "print job stays in the queue"
_c, _e, rows = retrieve(rewritten, "contractor")
print("rewritten first:", rows[0]["chunk_id"])
PY
```

Expected:

- `printer-queue` is absent from the original result list.
- `printer-queue` is in the corpus and eligible for a contractor.
- The original question shares no content terms with `printer-queue`, so the miss is a vocabulary mismatch.
- The rewritten query `print job stays in the queue` retrieves `printer-queue` at rank 1.
