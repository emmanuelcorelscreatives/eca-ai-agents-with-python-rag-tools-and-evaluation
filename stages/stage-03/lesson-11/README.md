# Stage 3, Lesson 11: Structure-Aware & Contextual Chunking: Preventing Split-Policy & Lost-Header Failures

This lab chunks the extracted help-desk blocks. A naive chunker cuts fixed 90-character windows and can split a policy. The structure-aware chunker keeps each rule whole, and the contextual chunker prepends the source file, the heading path, and the line or page.

```bash
cd stages/stage-03/lesson-11
uv sync
uv run python naive/naive_chunk.py
uv run python -m doc_chunk.demo --view all
uv run python -m doc_chunk.demo --view policy
uv run python -m doc_chunk.demo --view context
uv run python -m doc_chunk.demo --view tables
uv run pytest -v
```
