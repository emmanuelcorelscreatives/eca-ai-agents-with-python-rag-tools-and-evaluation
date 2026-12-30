# Lesson 20: Handling Conflicting Policies, Ambiguous Queries & Clean Abstention

This lab continues Stage 5, Grounded Generation, Citations & Abstention. It builds on Lessons 18 and 19.

Lessons 18 and 19 checked that a citation names an exact span and that the cited span supports the claim. That is not enough when two retrieved policies disagree, when the question does not say which policy applies, or when no retrieved chunk has verified evidence.

An employee asks `How do staff join the office Wi-Fi?`. The 2025 policy says to join with the shared 2025 password. The 2027 policy says staff sign in with an account and the shared password was retired. A naive answer copies the 2025 sentence and cites `[wifi-staff-2025:0-93]`.

The decision checks four outcomes in order:

1. If the Wi-Fi question does not say staff, visitor, or guest, ask `Are you staff, or a visitor?`
2. If the staff question retrieves both `wifi-staff` and `wifi-staff-2025`, withhold the answer and report a conflict.
3. If the question asks about the guest network and `wifi-guest` is retrieved, answer with that span.
4. Otherwise abstain with `I don't have verified evidence.`

The decision in this lab is deterministic. It does not call a language model. Lesson 21 ships the tested citation-verified hybrid RAG engine.

## Run

```bash
cd stages/stage-05/lesson-20
uv sync
uv run python -m grounded.demo --view naive --case conflict --role employee
uv run python -m grounded.demo --view evidence --case conflict --role employee
uv run python -m grounded.demo --view decide --case conflict --role employee
uv run python -m grounded.demo --view decide --case ambiguous --role employee
uv run python -m grounded.demo --view decide --case no-evidence --role employee
uv run python -m grounded.demo --view decide --case clear --role employee
uv run pytest -v
```

## What the runs show

- The naive answer quotes the shared 2025 password and cites `[wifi-staff-2025:0-93]`.
- The evidence view shows both staff policies for the employee.
- The staff question is a conflict, and the answer is withheld.
- The question `How do I join the Wi-Fi?` gets the clarifying question `Are you staff, or a visitor?`
- The parking question abstains with `I don't have verified evidence.`
- The guest network question is answered and cites `[wifi-guest:0-70]`.
- `uv run pytest -v` reports 8 passed.

See the course guide [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md) for the commands and the line-by-line explanation.
