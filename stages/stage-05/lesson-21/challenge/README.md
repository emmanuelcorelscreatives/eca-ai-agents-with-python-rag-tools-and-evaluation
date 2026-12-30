# Stage 5 mini-challenge

An employee asks: `Who keeps the loaner laptop stock list?`

The chunk that answers that question is `laptop-admin-stock`:

`Administrators keep the loaner laptop stock list and approve equipment exceptions.`

That chunk is allowed only for the admin role.

1. Run the engine as an employee for the stock case. Record the eligible count, whether `laptop-admin-stock` is retrieved, and the engine status.
2. Run the same case as an admin. Record the eligible count, the citation, and the verification status.
3. Explain why the employee result is an abstention rather than a leak of the admin chunk.

Do not change `allowed_roles` to force the admin chunk into the employee results.
