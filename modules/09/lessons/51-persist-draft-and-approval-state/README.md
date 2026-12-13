# 51. Persist Draft and Approval State

[Course index](../../../../README.md)

## Learning objective

Store draft identity, version, requester, status and reviewer decision.

## Materials

- [draft_state.py](resources/01-draft_state.py) — Runnable synthetic SQLite example for creating, reading, editing, and recording draft decisions. SQLite behavior follows the official Python and SQLite documentation. ([docs.python.org](https://docs.python.org/3/library/sqlite3.html?utm_source=openai))

## Check your understanding

Drafts and decisions survive beyond a single model response.

## Next lesson

Next, bind a decision to the exact payload reviewed.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [draft_state.py](practice/draft_state.py)
