# Stage 5 mini-challenge solution

From `stages/stage-05/lesson-21`:

```bash
uv run python -m grounded.demo --view engine --case stock --role employee
uv run python -m grounded.demo --view engine --case stock --role admin
```

Expected:

- As an employee, 11 of 13 chunks are eligible. `laptop-admin-stock` is not retrieved. The engine abstains with `I don't have verified evidence.` and citation `none`.
- As an admin, 13 of 13 chunks are eligible. The engine answers `Administrators keep the loaner laptop stock list and approve equipment exceptions.` with citation `[laptop-admin-stock:0-82]`, and verification is `supported`.
- The access filter runs before ranking, so the employee never receives the admin chunk. Abstention is the correct result when the caller is not allowed to see the evidence.
