# 64. Evaluate Ticket and Approval Behavior

[Course index](../../../../README.md)

## Learning objective

Check ticket-field accuracy, missing information and correct approval transitions.

## Materials

- [tests/test_ticket_eval.py](resources/01-tests-test_ticket_eval.py) — Runnable practice evaluator for separate ticket-field, missing-information, and approval-transition checks. Its observed records are synthetic examples; substitute captures from the application for an application evaluation. Pytest supports the assertions and named parametrized cases used here. ([docs.pytest.org](https://docs.pytest.org/en/stable/how-to/assert.html?utm_source=openai))
- [Ticket and approval evaluation record](resources/02-Ticket-and-approval-evaluation-record.txt) — Keep the expected contract separate from observed application evidence, including the outcome of denied actions. Checking authorization on each operation and tying approval to the action being executed are supported security practices. ([cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html?utm_source=openai))

## Check your understanding

Ticket quality and permission enforcement have distinct checks.

## Next lesson

Next, examine where automated judging helps and misleads.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [test_ticket_eval.py](practice/tests/test_ticket_eval.py)
