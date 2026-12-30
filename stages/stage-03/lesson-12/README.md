# Stage 3, Lesson 12: Milestone 1 — Building a Verified Corpus Manifest & Reproducible Ingestion Pipeline

This lab records what was ingested. A naive manifest lists file names and stores no hash, no version, and no access label. The verified manifest stores a hash, a version, a status, and an access label for every document, keeps held-back rows with their reasons, and produces the same manifest hash on a second run.

```bash
cd stages/stage-03/lesson-12
uv sync
uv run python naive/naive_manifest.py
uv run python -m corpus_manifest.demo --view all
uv run python -m corpus_manifest.demo --view included
uv run python -m corpus_manifest.demo --view held
uv run python -m corpus_manifest.demo --view verify
uv run pytest -v
```

Cheat sheet: [Lesson_12_Cheat_Sheet.pdf](Lesson_12_Cheat_Sheet.pdf)
