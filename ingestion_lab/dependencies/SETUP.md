# Lesson 20 PDF setup successor — Python 3.12

Lesson 4's base requirements pin Pydantic and pytest, not pypdf. Replace the
lesson 20 assumption “existing pinned project environment with pypdf installed”
with this **separate, optional PDF profile**. Keep original lesson downloads.

Reviewed release: **pypdf 7.3.1**, selected from official PyPI metadata on
2026-12-12, non-yanked at acquisition; `Requires-Python: >=3.10`, pure Python
`py3-none-any` wheel. This profile is tested on **Python 3.12.3**. The only base
conditional dependency is typing_extensions for Python <3.11, so this one-wheel
lock is deliberately for **Python 3.12**, not a complete Python 3.10 lock. No
extras are requested. License: **BSD-3-Clause** (retain wheel's bundled copyright,
conditions and disclaimer if redistributing it). The wheel is not bundled here.

Artifact: `pypdf-7.3.1-py3-none-any.whl`

SHA-256: `2068a8b29c28e498eb1c1fe531c53ef8f9be323252cb42fb9b3d1d3190ea91c3`

Official metadata and wheel URLs, retrieval time and metadata digest are recorded
in `pypdf-provenance.json`. Matching PyPI's published hash establishes that those
bytes match that release's index record; it is not a signature, an independent
publisher identity attestation or a security audit. No vulnerabilities were listed
by that metadata at acquisition; that is not a claim of no vulnerabilities.

## Prepare once, using an already verified local wheel

Use a course-owned private directory. Paths below are placeholders. Obtain the
exact wheel from the recorded official URL using an authorized acquisition, verify
its SHA-256, then keep it in `/PRIVATE/wheelhouse`. Do not use a floating latest
version or install from a model/third-party download. No system or shared venv.

```sh
python3.12 -m venv /PRIVATE/lesson20-pdf-venv
/PRIVATE/lesson20-pdf-venv/bin/python -m pip --isolated --disable-pip-version-check install --no-index --no-deps --no-cache-dir --require-hashes --find-links /PRIVATE/wheelhouse -r ingestion_lab/dependencies/requirements-pdf.lock
```

Run from this repository root with that interpreter (do not reactivate the
lesson 4 environment or modify its saved lock):

```sh
/PRIVATE/lesson20-pdf-venv/bin/python -m unittest discover -s ingestion_lab/tests -k test_actual_pypdf_profile -v
/PRIVATE/lesson20-pdf-venv/bin/python -m ingestion_lab --pdf --output /PRIVATE/new-pdf-report
```

Expected focused test: one pass with no skip. Expected each snapshot:
`failed=2 ok=5 review=2 unsupported=1`. Exit 0 means the report exists, not that
all inputs succeeded. The table and blank PDF require review, bad PDF and bad
UTF-8 fail, and the DOCX placeholder is unsupported. No OCR or encrypted-PDF
crypto extras, semantic retrieval, indexing, provider calls, auth or concurrency
validation. Keep the output private because it includes the fictional restricted
note. Do not parse arbitrary untrusted PDFs using this teaching harness.

For the **original lesson 20** exercise, copy its two fenced Python files into a
fresh private workspace, run `make_samples.py` then `extract.py` with this same
interpreter. Their sample set has no two lesson 68 Markdown inputs; expect
`ok=3`, `review=2`, `failed=2`, `unsupported=1` across eight entries. Only four
nonempty text outputs should exist. Blank, broken, bad-encoding and unsupported
inputs must not produce success artifacts (the table text is review-only).
Original scripts use relative paths: run inside that fresh workspace, not inside
the course source tree or a prior output directory. They are a separate exercise
from the ingestion CLI. Do not merge their count denominators.
