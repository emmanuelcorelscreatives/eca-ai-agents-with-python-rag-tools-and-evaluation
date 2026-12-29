# Stage 1, Lesson 4: Mapping Trust Boundaries: Untrusted Users, Untrusted Docs, Tool Permissions & Data Classification

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

Lesson 3 wrote the acceptance contract. This lesson maps where trust changes hands. The help-desk agent receives questions from users, reads documents, and may call tools. None of those inputs is automatically trustworthy.

You build:

- **`trust_map.json`**: four boundaries. TB-01 untrusted users, TB-02 untrusted documents, TB-03 tool permissions, TB-04 data classification.
- **`data_classification.json`**: each Lesson 1 document labeled internal or restricted, plus which inputs are untrusted.
- **`naive/trust_everything.py`**: the failure-first example that believes a role written in the question, follows instructions inside a document, and runs denied tools.
- **`src/helpdesk_trust/`**: classification and boundary checks that use the authenticated session role.
- **`cases/crossings.json`**: five sample crossings.
- **pytest checks** that run offline.

## Run it

```bash
cd stages/stage-01/lesson-04
uv sync --locked
uv run python naive/trust_everything.py
uv run python -m helpdesk_trust.show --map
uv run python -m helpdesk_trust.show --classification
uv run python -m helpdesk_trust.show --cases cases/crossings.json
uv run python -m pytest -v
```

## Stage 1 mini-challenge

Add crossing C6 in [challenge/README.md](challenge/README.md). The solution is in [solution/README.md](solution/README.md).

Cheat sheet: [Lesson_04_Cheat_Sheet.pdf](Lesson_04_Cheat_Sheet.pdf).
