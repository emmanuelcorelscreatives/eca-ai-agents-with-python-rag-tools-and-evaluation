# Stage 3, Lesson 10: Clean Extraction from PDF, Markdown, HTML & Tables While Preserving Headings & Provenance

This lab extracts the fictional ExampleCorp help-desk documents. A naive extractor flattens every source into plain lines and drops the heading path and the source location. The governed extractors keep the heading path, and they record the line or page where each block came from.

```bash
cd stages/stage-03/lesson-10
uv sync
uv run python naive/naive_extract.py
uv run python -m doc_extract.demo --view all
uv run python -m doc_extract.demo --view markdown
uv run python -m doc_extract.demo --view html
uv run python -m doc_extract.demo --view pdf
uv run python -m doc_extract.demo --view table
uv run pytest -v
```
