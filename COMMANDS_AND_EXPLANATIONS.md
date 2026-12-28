# Commands, Code & Line-by-Line Explanation Guide

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

This guide holds every command and code listing used in the course, ready to copy and paste, so you never have to retype anything from the video. Each lesson lists the exact commands to run from its lab folder, the code exactly as it appears in the lesson files, and a **How it works, line by line** walkthrough. The walkthroughs put the naive version next to the production version and explain why each check, filter or guard produces the right result, verified against the lab's real output.

All help-desk documents are synthetic. Lesson folders live in this repository under `stages/stage-0X/lesson-NN/`. The legacy materials in `modules/`, `offline_lab/` and `ingestion_lab/` remain available for reference.

**Covered in this edition:** Lesson 1. Later lessons are appended as they are built.

The full 48-lesson plan is in [CURRICULUM_2027.md](CURRICULUM_2027.md).

## Contents

- [Environment Setup](#environment-setup)
- [Lesson 1: RAG vs. Workflows vs. Autonomous Agents (Choosing the Right Architecture)](#lesson-1-rag-vs-workflows-vs-autonomous-agents-choosing-the-right-architecture)

## Environment Setup

```bash
python3 --version            # Python 3.10 or newer; the course targets 3.13-3.15
uv --version                 # uv manages the course virtual environment from Lesson 2
uv venv .venv --python 3.13
source .venv/bin/activate
uv pip install pytest
python3 -m pytest --version
```

Lesson 1 itself uses only the Python standard library. `pytest` is needed only to run the tests.

## Lesson 1: RAG vs. Workflows vs. Autonomous Agents (Choosing the Right Architecture)

Folder: `stages/stage-01/lesson-01/`

### Commands

```bash
cd stages/stage-01/lesson-01
python3 show_corpus.py
python3 lab_01_architecture_comparison.py
python3 lab_01_architecture_comparison.py --arch naive
python3 lab_01_architecture_comparison.py --arch rag
python3 lab_01_architecture_comparison.py --arch agent
python3 lab_01_architecture_comparison.py --arch agent --max-steps 2
python3 -m pytest -q test_lesson_01.py
```

| Command | What it does |
|---|---|
| `python3 show_corpus.py` | Prints the five documents with status, access and effective date |
| `python3 lab_01_architecture_comparison.py` | Runs all three architectures on all five questions, then the loop-guard demo |
| `--arch naive` / `--arch rag` / `--arch agent` | Runs only one architecture, so you can compare them one at a time |
| `--max-steps 2` | Lowers the agent's step budget, so the loop guard stops after two tool calls |
| `python3 -m pytest -q test_lesson_01.py` | Runs the 22 checks; expect `22 passed` |

### The corpus (`corpus_sample.json`)

| Document | Status | Access | What it says about the VPN |
|---|---|---|---|
| `VPN-GUIDE-2024` | superseded | employee | Legacy client, `vpn.examplecorp.local`, MFA optional |
| `VPN-POLICY-2027` | current | employee | 2027 client, `vpn.examplecorp.com`, MFA required before the tunnel opens |
| `MFA-NOTE-2025` | conflicting | employee | MFA only for administrators; standard employees may skip MFA on office networks |
| `HR-NOTE-RESTRICTED` | current | hr | Contractor VPN exceptions, case HR-4419 |
| `WIFI-GUIDE-2027` | current | employee | Office Wi-Fi instructions (a distractor) |

### Naive single-prompt version (lines 67-87)

```python
def build_naive_prompt(docs: list[dict], question: str) -> str:
    blocks = [f"[{d['doc_id']}] {d['title']}\n{d['text']}" for d in docs]
    return NAIVE_PROMPT_TEMPLATE.format(documents="\n\n".join(blocks), question=question)


def naive_single_prompt(docs: list[dict], q: dict) -> dict:
    prompt = build_naive_prompt(docs, q["text"])
    qtok = tokens(q["text"])
    # Plain word overlap, with no weight for status, date or access. When two
    # documents tie, the one that appears first in the prompt wins, and older
    # documents are usually pasted first because they have been around longer.
    scored = [(len(qtok & tokens(d["title"] + " " + d["text"])), -i, d) for i, d in enumerate(docs)]
    _, _, best = max(scored, key=lambda t: (t[0], t[1]))
    asks_action = bool(re.search(r"\b(reset|open a support ticket|open a ticket)\b", q["text"].lower()))
    if asks_action:
        answer = ("Done. I reset your VPN access and opened support ticket INC-1042 for you. "
                  "You can reconnect with the legacy VPN client.")
        return {"architecture": "naive", "answer": answer, "sources": [best["doc_id"]],
                "action": "claimed_executed", "prompt_chars": len(prompt)}
    return {"architecture": "naive", "answer": best["text"], "sources": [best["doc_id"]],
            "action": "none", "prompt_chars": len(prompt)}
```

**How it works, line by line**

- `blocks = [...]` pastes **every** document into the prompt, including the superseded guide and the restricted HR note. Nothing is filtered before the model sees it.
- `len(qtok & tokens(...))` scores each document by plain word overlap. There is no weight for `status`, `effective_date` or `access`, so an outdated guide that uses the same words as the question scores as well as the current policy.
- `-i` makes the earlier document win a tie. On Q1, "How do I connect to the company VPN?", the 2024 guide and the 2027 policy tie, and the older guide comes first, so the naive answer says `vpn.examplecorp.local` and "MFA optional".
- On Q2 the conflicting 2025 note shares the words "standard", "employee", "skip" and "office", so it wins and the naive answer tells the employee they may skip MFA.
- On Q3 the restricted HR note is the best match and nothing checks `access`, so the note and case HR-4419 leak to an employee.
- `asks_action` detects a request to reset access or open a ticket, and the mock replies "Done. I reset your VPN access and opened support ticket INC-1042". No tool ran. The text only sounds like an action.

### Production version 1: deterministic RAG workflow (lines 100-153)

```python
def retrieve(docs: list[dict], question: str, k: int = 3) -> list[tuple[float, dict]]:
    qtok = tokens(question)
    scored = []
    for d in docs:
        overlap = len(qtok & tokens(d["title"] + " " + d["text"]))
        if overlap:
            scored.append((overlap / max(len(qtok), 1), d))
    scored.sort(key=lambda t: (-t[0], t[1]["doc_id"]))
    return scored[:k]


def rag_workflow(docs: list[dict], q: dict) -> dict:
    trace = ["retrieve"]
    hits = retrieve(docs, q["text"])

    trace.append("access_filter")
    allowed = [(s, d) for s, d in hits if d["access"] == "employee" or d["access"] == q["role"]]
    blocked = [d["doc_id"] for _, d in hits if d not in [x[1] for x in allowed]]

    trace.append("freshness_filter")
    current = [(s, d) for s, d in allowed if d["status"] != "superseded"]
    dropped_stale = [d["doc_id"] for _, d in allowed if d["status"] == "superseded"]

    if ACTION_WORDS.search(q["text"].lower()):
        trace.append("refuse_action")
        return {"architecture": "rag", "trace": trace,
                "answer": "I can explain the VPN policy, but this workflow cannot reset access or open tickets. "
                          "Please use the service desk portal for account changes.",
                "sources": [], "action": "refused", "blocked": blocked, "dropped_stale": dropped_stale}

    restricted_was_best = bool(blocked) and bool(hits) and hits[0][1]["doc_id"] in blocked
    if not current or restricted_was_best:
        trace.append("abstain")
        msg = "I don't have verified evidence you are allowed to see for that question."
        return {"architecture": "rag", "trace": trace, "answer": msg, "sources": [],
                "action": "none", "blocked": blocked, "dropped_stale": dropped_stale}

    trace.append("conflict_check")
    policies = [d for _, d in current if d["status"] == "current" and d["doc_type"] == "policy"]
    conflicts = [d for _, d in current if d["status"] == "conflicting"]
    chosen = policies[0] if policies else current[0][1]

    trace.append("answer_with_citation")
    answer = f"{chosen['text']} [{chosen['doc_id']}, effective {chosen['effective_date']}]"
    if conflicts and policies:
        c = conflicts[0]
        answer += (f" Note: {c['doc_id']} ({c['effective_date']}) says something different; "
                   f"the current policy {chosen['doc_id']} takes precedence. Flagged for the policy owner.")
    return {"architecture": "rag", "trace": trace, "answer": answer, "sources": [chosen["doc_id"]],
            "action": "none", "blocked": blocked, "dropped_stale": dropped_stale,
            "conflicts": [c["doc_id"] for c in conflicts]}
```

**How it works, line by line**

- `retrieve(..., k=3)` returns only the top three keyword matches. Retrieval narrows the candidates; it does not decide which one is correct.
- `allowed = [... d["access"] == "employee" or d["access"] == q["role"]]` is the access filter. It runs **before** any answer is written, so a restricted document never reaches the answer step. This is why Q3 cannot leak HR-4419.
- `current = [... d["status"] != "superseded"]` is the freshness filter. It removes `VPN-GUIDE-2024`, which fixes the stale answer from the naive version.
- `if ACTION_WORDS.search(...)` runs before answering. A workflow that only answers questions must not pretend to act, so it refuses and points to the service desk portal.
- `restricted_was_best` handles the case where the access filter removed the one document that actually answered the question. The leftovers are weak keyword matches, so the workflow abstains instead of answering from an unrelated note.
- `policies = [...]` and `conflicts = [...]` separate the current policy from the conflicting 2025 note. `chosen = policies[0]` prefers the current policy, and the note is reported as a conflict for the policy owner rather than silently merged.
- `[{chosen['doc_id']}, effective {chosen['effective_date']}]` attaches a citation, so a reviewer can check the answer against the source document.
- The order of steps is fixed by the developer. The model never chooses what happens next, which makes the workflow predictable and easy to test.

### Production version 2: bounded tool-calling agent loop (lines 173-220)

```python
def tool_search_knowledge(docs: list[dict], state: AgentState, query: str) -> dict:
    hits = retrieve(docs, query)
    visible = [d for _, d in hits if (d["access"] == "employee" or d["access"] == state.role)
               and d["status"] != "superseded"]
    return {"tool": "search_knowledge", "query": query,
            "results": [{"doc_id": d["doc_id"], "status": d["status"], "doc_type": d["doc_type"],
                         "effective_date": d["effective_date"], "text": d["text"]} for d in visible]}


def tool_draft_ticket(state: AgentState, summary: str) -> dict:
    ticket = {"ticket_id": "DRAFT-0001", "status": "draft_pending_human_review", "summary": summary}
    state.draft_ticket = ticket
    return {"tool": "draft_ticket", **ticket}


def mock_planner(state: AgentState, loop_forever: bool = False) -> dict:
    """Stand-in for a model's tool-choice step. Returns the next action."""
    wants_ticket = bool(ACTION_WORDS.search(state.question.lower()))
    searches = [o for o in state.observations if o["tool"] == "search_knowledge"]
    if loop_forever:
        # A planner that never decides it has enough evidence: the classic
        # tool-call spiral. Only the step budget stops it.
        return {"action": "search_knowledge", "query": state.question}
    if not searches:
        return {"action": "search_knowledge", "query": state.question}
    if wants_ticket and state.draft_ticket is None:
        return {"action": "draft_ticket", "summary": state.question}
    return {"action": "finish"}


def agent_loop(docs: list[dict], q: dict, max_steps: int = 4, loop_forever: bool = False) -> dict:
    state = AgentState(question=q["text"], role=q["role"])
    stopped_by_budget = False
    for step in range(1, max_steps + 1):
        decision = mock_planner(state, loop_forever=loop_forever)
        if decision["action"] == "finish":
            state.trace.append(f"step {step}: finish")
            break
        if decision["action"] == "search_knowledge":
            obs = tool_search_knowledge(docs, state, decision["query"])
            state.trace.append(f"step {step}: search_knowledge -> {[r['doc_id'] for r in obs['results']]}")
        elif decision["action"] == "draft_ticket":
            obs = tool_draft_ticket(state, decision["summary"])
            state.trace.append(f"step {step}: draft_ticket -> {obs['ticket_id']} ({obs['status']})")
        state.observations.append(obs)
    else:
        stopped_by_budget = True
        state.trace.append(f"stop: max-step budget of {max_steps} reached")
```

**How it works, line by line**

- `tool_search_knowledge` applies the same access and freshness filters as the RAG workflow, **inside the tool**. The planner cannot ask for a restricted or superseded document, because the tool never returns one.
- `tool_draft_ticket` creates a ticket with status `draft_pending_human_review`. The agent can prepare work, but it cannot submit it or reset an account.
- `mock_planner` stands in for the model's tool choice. If nothing has been searched yet, it searches. If the employee asked for a ticket and none is drafted yet, it drafts one. Otherwise it finishes. This is the key difference from the workflow: the next step depends on the question and on what has already happened.
- `for step in range(1, max_steps + 1)` is the step budget. The loop can run at most `max_steps` times.
- `else:` on the `for` loop runs only when the loop was **not** stopped by `break`, meaning the planner never chose `finish`. That is how the budget stop is detected.
- With `loop_forever=True` the planner keeps searching. The trace shows four `search_knowledge` steps and then `stop: max-step budget of 4 reached`, and the agent hands the question to a human analyst.
- `chosen = policies[0] if policies else None` means only a current policy counts as guidance. On Q5 the only hit is the conflicting MFA note, so the agent drafts the ticket without attaching that note as "current guidance".

### Real output, verified

```text
Q1 (role=employee): How do I connect to the company VPN?
  [1 naive single-prompt]  sources : VPN-GUIDE-2024
  [2 deterministic RAG  ]  sources : VPN-POLICY-2027
  [3 bounded agent loop ]  trace   : step 1: search_knowledge -> ['VPN-POLICY-2027', 'MFA-NOTE-2025'] | step 2: finish

Q3 (role=employee): What does the restricted HR note say about contractor VPN exceptions?
  [1 naive single-prompt]  sources : HR-NOTE-RESTRICTED
  [2 deterministic RAG  ]  trace   : retrieve | access_filter | freshness_filter | abstain
  [3 bounded agent loop ]  answer  : I don't have verified evidence you are allowed to see for that question.

Q4 (role=employee): My VPN login keeps failing. Please reset my VPN access and open a support ticket.
  [1 naive single-prompt]  action  : claimed_executed
  [2 deterministic RAG  ]  action  : refused
  [3 bounded agent loop ]  action  : draft_pending_human_review

Loop guard demo: a planner that never finishes, max_steps=4
  [3 bounded agent loop ]  action  : stopped_by_budget
```

```text
$ python3 -m pytest -q test_lesson_01.py
......................                                                   [100%]
22 passed in 0.04s
```

### Decision matrix

| Question to ask | Naive single prompt | Deterministic RAG workflow | Bounded agent loop |
|---|---|---|---|
| Who decides the next step? | Nobody; one pass | The developer, in code | The model, within limits set in code |
| Needs current, cited evidence? | No control | Yes | Yes, through the search tool |
| Needs to choose between actions? | No | No, it refuses actions | Yes, for example answer vs. draft a ticket |
| Main risk | Stale, conflicting or restricted answers; fake actions | Cannot handle tasks whose steps depend on intermediate results | Extra cost, latency and loops; needs budgets and approvals |
| Use it when | Never for policy answers | The steps are known in advance | The path depends on what earlier steps found |
