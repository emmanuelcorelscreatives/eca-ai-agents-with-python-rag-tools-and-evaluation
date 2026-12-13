# 46. Authorize Every Tool Operation

[Course index](../../../../README.md)

## Learning objective

Recheck identity and resource permissions server-side when a tool executes.

## Materials

- [authorization.py](resources/01-authorization.py) — Runnable, standard-library example of per-operation document and draft authorization.
- [demo.py](resources/02-demo.py) — Exercise allowed, restricted, spoofed-identity, missing-identity, and revoked-permission calls without external services.
- [Authorization boundary check](resources/03-Authorization-boundary-check.txt) — Apply the lesson’s per-call authorization pattern to another narrowly scoped tool.

## Check your understanding

An allowed tool still needs authorization for this user and resource.

## Next lesson

Next, stop loops that use too much time or too many calls.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [authorization.py](practice/authorization.py)
- [demo.py](practice/demo.py)
