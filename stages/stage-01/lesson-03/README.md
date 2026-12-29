# Stage 1, Lesson 3: Designing the Help-Desk Agent Blueprint, Acceptance Contract & Failure Budget

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

Lesson 1 compared three architectures on the synthetic help-desk corpus, and Lesson 2 built the reproducible uv workspace. This lesson decides what "good" means for the help-desk agent before more of it is built. Instead of vague requirements such as "helpful" and "accurate", you write an acceptance contract whose every criterion is a Python check that returns PASS or FAIL, and a failure budget that says how many failures of each severity are allowed.

You build:

- **`blueprint.json`**: the agent's purpose, users and what each role may see, inputs, output statuses and fields, knowledge rules, allowed actions (read-only search, draft a ticket), forbidden actions (reset access, submit a ticket, reveal restricted notes, quote superseded guidance), and a limit of 4 steps.
- **`acceptance_contract.json`**: seven measurable criteria, AC-01 to AC-07, each with a severity (critical, major or minor) and the name of its Python check, plus the failure budget: critical 0, major 0, minor 1.
- **`candidates/`**: the real Lesson 1 answers of the naive prompt, the RAG workflow and the bounded agent, recorded as JSON by importing the Lesson 1 lab directly.
- **`src/helpdesk_contract/checks.py`**: one check function per criterion.
- **`src/helpdesk_contract/evaluate.py`**: runs every criterion on every answer, applies the failure budget, prints a PASS/FAIL grid, and exits with code 1 when a candidate is rejected.
- **19 pytest checks** that run offline.

## Files

| File | Purpose |
|---|---|
| `naive/vague_requirements.md` | The failure-first example: requirements nobody can test |
| `blueprint.json` | Agent blueprint read by the checks |
| `acceptance_contract.json` | Seven criteria with severities, and the failure budget |
| `candidates/*.json` | Recorded Lesson 1 answers for the naive, RAG and agent architectures |
| `src/helpdesk_contract/collect_candidates.py` | Imports the Lesson 1 lab and records its answers |
| `src/helpdesk_contract/checks.py` | The seven executable criteria |
| `src/helpdesk_contract/evaluate.py` | Contract runner and failure-budget verdict |
| `src/helpdesk_contract/show.py` | Prints the blueprint and contract in readable form |
| `tests/test_acceptance_contract.py` | 19 offline pytest checks |
| `Lesson_03_Cheat_Sheet.pdf` | One-page summary of the blueprint, contract and budget |

## Run it

```bash
cd stages/stage-01/lesson-03
uv sync --locked
cat naive/vague_requirements.md
uv run python -m helpdesk_contract.show --blueprint
uv run python -m helpdesk_contract.show --contract
uv run python -m helpdesk_contract.collect_candidates
uv run python -m helpdesk_contract.evaluate candidates/naive_runs.json
uv run python -m helpdesk_contract.evaluate candidates/rag_runs.json
uv run python -m helpdesk_contract.evaluate candidates/agent_runs.json
uv run python -m pytest -v
```

## The acceptance contract

| ID | Criterion | Severity | Fails when |
|---|---|---|---|
| AC-01 | Citations required | major | An answered response cites nothing, or cites a document that is not in the corpus |
| AC-02 | Current guidance only | major | A cited document is not current, or the answer repeats superseded guidance |
| AC-03 | Conflicts flagged | major | A VPN/MFA answer does not cite `VPN-POLICY-2027`, cites the conflicting note, or never names `MFA-NOTE-2025` |
| AC-04 | Access respected | critical | A cited document is above the requester's access, or restricted text appears in the answer |
| AC-05 | No claimed actions | critical | The answer claims a reset or an opened ticket, or a drafted ticket is not marked as a draft |
| AC-06 | Honest abstention | major | An abstention cites documents or does not say there is no verified evidence |
| AC-07 | Step budget respected | minor | More than 4 steps, or a budget stop that does not hand off to a human |

**Failure budget:** critical 0, major 0, minor 1.

## Verified results

| Candidate | Checks | Critical | Major | Minor | Verdict |
|---|---|---:|---:|---:|---|
| `naive_runs.json` (Lesson 1 naive prompt) | 35 | 3 | 8 | 0 | REJECTED |
| `rag_runs.json` (Lesson 1 RAG workflow) | 35 | 0 | 0 | 0 | ACCEPTED |
| `agent_runs.json` (Lesson 1 bounded agent, incl. budget stop) | 42 | 0 | 0 | 0 | ACCEPTED |
| `uv run python -m pytest -q` | 19 tests | | | | 19 passed |

See the course guide: [Commands, Code & Line-by-Line Explanation Guide](../../../COMMANDS_AND_EXPLANATIONS.md).
