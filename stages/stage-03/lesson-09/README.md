# Stage 3, Lesson 9: Corpus Governance: Inventorying Messy Docs, Stale Policies, Conflicts & Access-Control Metadata

This lab inventories the fictional ExampleCorp help-desk documents. A naive inventory treats every file as current and employee-visible. The governed inventory records status, effective date, and access, and it holds back superseded, conflicting, restricted, and incomplete documents.

The corpus files in `corpus/` are the synthetic documents from the Stage 1 corpus sample, plus one draft note with missing metadata.

```bash
cd stages/stage-03/lesson-09
uv sync
uv run python naive/naive_inventory.py
uv run python -m corpus_inventory.demo --view all
uv run python -m corpus_inventory.demo --view stale
uv run python -m corpus_inventory.demo --view conflicts
uv run python -m corpus_inventory.demo --view restricted
uv run python -m corpus_inventory.demo --view missing
uv run python -m corpus_inventory.demo --view eligible
uv run pytest -v
```
