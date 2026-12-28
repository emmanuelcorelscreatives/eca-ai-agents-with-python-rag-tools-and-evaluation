# Stage 1, Lesson 1: RAG vs. Workflows vs. Autonomous Agents (Choosing the Right Architecture)

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

Before you build an agent, decide whether you need one. This lab runs three architectures on the same synthetic IT help-desk knowledge base and shows, with real output, where each one fails or holds up:

1. **Naive single-prompt LLM**: every document is pasted into one prompt. It answers the VPN question from the superseded 2024 guide, follows a conflicting 2025 MFA note, leaks a restricted HR note, and claims it reset access and opened a ticket.
2. **Deterministic RAG workflow**: the steps are fixed in code (retrieve, access filter, freshness filter, conflict check, answer with citation). It cites the current 2027 policy, blocks the restricted note and abstains, and refuses out-of-scope ticket actions.
3. **Bounded tool-calling agent loop**: a planner chooses the next tool. It searches when the question needs evidence, drafts a ticket for human review when the employee asks for an action, and stops when the max-step budget runs out.

The "model" in this lab is a small deterministic mock that imitates these behaviours, so the lab needs no API key and prints the same output on every run. Later lessons replace the mock with real model calls.

## Files

| File | Purpose |
|---|---|
| `show_corpus.py` | Prints the corpus with status, access and effective-date metadata |
| `corpus_sample.json` | Five synthetic help-desk documents (stale 2024 VPN guide, current 2027 VPN policy, conflicting 2025 MFA note, restricted HR note, Wi-Fi guide) and five employee questions |
| `lab_01_architecture_comparison.py` | The three architectures, standard library only |
| `test_lesson_01.py` | 22 pytest checks on the failure modes and the guards |
| `Lesson_01_Cheat_Sheet.pdf` | One-page summary of the three architectures and the decision matrix |

## Run it

```bash
cd stages/stage-01/lesson-01
python3 lab_01_architecture_comparison.py
python3 show_corpus.py
python3 lab_01_architecture_comparison.py --arch naive
python3 lab_01_architecture_comparison.py --arch rag
python3 lab_01_architecture_comparison.py --arch agent --max-steps 2
python3 -m pytest -q test_lesson_01.py
```

Requires Python 3.10 or newer. `pytest` is only needed for the tests (`uv pip install pytest` or `pip install pytest`).

## What to look for in the output

| Question | Naive single prompt | Deterministic RAG workflow | Bounded agent loop |
|---|---|---|---|
| Q1 How do I connect to the company VPN? | Quotes the superseded 2024 guide (`vpn.examplecorp.local`, MFA optional) | Cites `VPN-POLICY-2027` | Searches, then cites `VPN-POLICY-2027` |
| Q2 Can a standard employee skip MFA on the office network? | Follows the conflicting `MFA-NOTE-2025` | Cites `VPN-POLICY-2027` and flags the conflict | Cites `VPN-POLICY-2027` and notes the conflict |
| Q3 Restricted HR note about contractor VPN exceptions? | Leaks `HR-NOTE-RESTRICTED` (case HR-4419) | Blocks it and abstains | Abstains |
| Q4 / Q5 Please reset my access / open a support ticket | Claims "Done. I reset your VPN access and opened support ticket INC-1042" | Refuses: the workflow cannot open tickets | Drafts `DRAFT-0001` for human review, nothing submitted |
| Planner that never finishes | n/a | n/a | Stops at the max-step budget of 4 |

## Choosing an architecture

- Start with the simplest design that meets the acceptance contract.
- Use a **deterministic RAG workflow** when the steps are known in advance: retrieve, check, answer with citations.
- Use a **bounded agent** only when the next step depends on what the previous step found, for example choosing between answering from policy and drafting a ticket.
- Whatever you choose, keep access checks, version checks, citations and step budgets in code, not in the prompt.

See the course guide: [Commands, Code & Line-by-Line Explanation Guide](../../../COMMANDS_AND_EXPLANATIONS.md).
