# 9. Manage Credentials and Configuration

[Course index](../../../../README.md)

## Learning objective

Load and validate local and deployment configuration without embedding or logging secrets.

## Materials

- [Configuration example and local ignore rule](resources/01-Configuration-example-and-local-ignore-rule.txt) — Copyable contents for the two shareable project files.
- [config.py](resources/02-config.py) — Complete settings loader for local and deployment environments.
- [check_config.py](resources/03-check_config.py) — Check required settings without making an API request or printing values.
- [Credential handoff checklist](resources/04-Credential-handoff-checklist.txt) — Apply the demonstrated boundary to an existing adapter and a future deployment.

## Check your understanding

The adapter can receive credentials without exposing them.

## Next lesson

Next, make transient API failures terminate predictably.

- [Extracted check_config.py](practice/check_config.py) — source-only copy; read the original resource for setup and checks.

- [Extracted config.py](practice/config.py) — source-only copy; read the original resource for setup and checks.
