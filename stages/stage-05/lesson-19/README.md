# Lesson 19: Automated Citation Verification & Catching Unsupported Claims Before They Reach Users

This lab continues Stage 5, Grounded Generation, Citations & Abstention. It builds on the Lesson 18 span-level citations.

Lesson 18 checked that a citation names a retrieved chunk and an exact span, and that the answer equals that span. A citation can pass those checks and still fail to support the claim.

The contractor asks `Can a contractor borrow a spare computer?`. The help desk log says `Contractor requests for a spare computer are logged by the help desk.` That sentence can be cited exactly, as `[laptop-request-log:0-69]`, and Lesson 18 still calls it grounded. The log does not say whether a contractor can borrow a spare computer.

A partial quote has the same problem. `Temporary workers receive loaner laptops` is the first 40 characters of the policy, cited as `[laptop-loaner:0-40]`. The quote is exact, and the condition `only after signing equipment forms` is gone.

The verifier runs the Lesson 18 checks first. If they reject the citation, the verifier keeps that rejection. If they pass, it asks whether the cited span includes both `loaner laptops` and `only after signing equipment forms`. A missing phrase means the citation is rejected: cited span does not support the claim.

The verifier in this lab is deterministic. It does not call a language model. Lesson 20 handles conflicting policies, ambiguous queries, and abstention.

## Run

```bash
cd stages/stage-05/lesson-19
uv sync
uv run python -m grounded.demo --view grounded --role contractor
uv run python -m grounded.demo --view structural --case log-span --role contractor
uv run python -m grounded.demo --view structural --case partial-span --role contractor
uv run python -m grounded.demo --view verify --case supported --role contractor
uv run python -m grounded.demo --view verify --case log-span --role contractor
uv run python -m grounded.demo --view verify --case partial-span --role contractor
uv run python -m grounded.demo --view verify --case wifi-span --role contractor
uv run pytest -v
```

## What the runs show

- The grounded policy answer cites `[laptop-loaner:0-76]` and passes the Lesson 18 checks.
- The log span passes the Lesson 18 checks and is rejected by the verifier. Both required phrases are missing.
- The partial span passes the Lesson 18 checks and is rejected by the verifier. The equipment-form condition is missing.
- The supported policy span is accepted: supported, citation supports the claim.
- The wireless span `[wifi-visitor:0-94]` passes the Lesson 18 checks and is rejected by the verifier.
- `uv run pytest -v` reports 8 passed.

See the course guide [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md) for the commands and the line-by-line explanation.
