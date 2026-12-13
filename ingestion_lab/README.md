# Versioned source extraction and ingestion handoff

This standalone exercise connects the **source side** of lesson 68 to lessons
19–24. It uses lesson 68's exact synthetic `vpn-policy` and `security-note`
texts, owners, audiences, dates and version change (North Gate → South Gate),
and lesson 20's UTF-8 text/Markdown, text PDF, visual table, blank PDF, malformed
PDF, invalid encoding and unsupported-format examples. The files are generated
locally by `samples.py`; no real policies, secrets or external downloads are
inputs. The DOCX placeholder is intentionally not a valid Office document.

**Boundary:** this is extraction → provenance-bearing ingestion records, not
extraction → index → retrieval. It does not call the separate offline keyword
lab, simulate semantic search, construct Chroma collections or call a provider.
Use lesson 68's original worksheet with your real course pipeline to test index
replacement and authorized retrieval (substitute only its embedding client as
directed). Lesson 86's real collection lifecycle exercise remains separate.

## Setup and run

From the Git repository root, use Python 3.10+ and choose a **new** private
output directory with an existing parent. `/YOUR/PRIVATE` below is a placeholder
for a directory you own; the command deliberately refuses to overwrite a prior
run. Only use these generated, bounded fixtures, not untrusted PDFs or private
company documents. Reports contain the simulated restricted note and must not
be served or handed to a learner-facing request path.

```sh
python3 -m unittest discover -s ingestion_lab/tests -v
python3 -m ingestion_lab --output /YOUR/PRIVATE/ingestion-text
```

Expected stdout in the default standard-library profile:

```text
v1: failed=1 ok=4 unavailable=4 unsupported=1
v2: failed=1 ok=4 unavailable=4 unsupported=1
Reports contain synthetic restricted passages; keep the output directory private.
```

Each run saves fresh `v1/` and `v2/` source directories with their own manifest,
and `v1-report.json` / `v2-report.json`. Exit 0 means reports were generated,
**not** that every input succeeded. Only `ok` records have
`ingestion_eligible: true`. Developer tests run seven standard-library checks;
with no PDF dependency an eighth test is explicitly skipped.

### Optional lesson 20 PDF path (real parser, offline only)

Use the [pinned Python 3.12 PDF setup successor](dependencies/SETUP.md).
It supplies the exact pypdf version, wheel SHA-256, official metadata provenance,
and isolated offline installation steps missing from the lesson 4 base setup.
Do not install into a shared or system environment. Then run with that interpreter:

```sh
python -m unittest discover -s ingestion_lab/tests -v
python -m ingestion_lab --pdf --output /YOUR/PRIVATE/ingestion-pdf
```

Expected for the separate PDF profile (not the dependency-free profile):
`v1: failed=2 ok=5 review=2 unsupported=1` and the same counts for `v2`.
If the dependency is absent, the explicit PDF CLI exits 2 before creating
output; the PDF test skips with a reason. The default profile never imports
`pypdf`, even if installed. PDF input caps are teaching constraints, not a
parser sandbox or assurance for untrusted PDFs.

| Input | Standard-library outcome | When `--pdf` is enabled |
|---|---|---|
| `vpn.md`, `security.md`, `guide.txt`, `handbook.md` | `ok` | `ok` |
| `bad-encoding.txt` | `failed/text_decoding_failed` | same |
| `unsupported.docx` | `unsupported/unsupported_format` | same |
| `policy.pdf` | `unavailable/pdf_backend_not_enabled` | `ok`, page 1: “VPN access requires manager approval.” |
| `table.pdf` | `unavailable/pdf_backend_not_enabled` | `review/known_table_check_layout`; extracted text is for inspection only |
| `blank.pdf` | `unavailable/pdf_backend_not_enabled` | `review/no_extractable_text_on_page`; not OCR |
| `broken.pdf` | `unavailable/pdf_backend_not_enabled` | `failed/file_or_pdf_read_failed` |

For PDF review, distinguish extractable text from layout fidelity. The table
flag is supplied by the synthetic manifest, not detected. A blank page and an
image-only page can both yield no extractable text; this example doesn't decide
which, and performs no OCR or fallback parsing. The Markdown handler preserves
simple ATX heading labels and physical line numbers; it is not a full Markdown
renderer and does not execute or resolve links, directives or markup.

## Exercise and solution checks

1. **Inspect extraction and provenance.** In the v1 report, find `vpn-policy`:
   expect version `1`, owner `Help Desk`, date `2026-01-01`, audiences
   `["staff", "security"]`, and lesson text under `VPN requests` on line **2**.
   Confirm its `sha256` equals the SHA-256 of the raw `vpn.md` bytes, not that
   of the extracted line. Compare `security-note`, which remains `restricted`
   with audience `["security"]`. This carries metadata; it does not authenticate
   a user or authorize viewing the report. Solution: `test_real_files_to_provenance_records`.
2. **Compare versioned snapshots.** In v2, `vpn-policy` is version `2`, date
   `2026-02-01`, with a changed raw digest and “South Gate.” Expect no “North
   Gate” in the v2 report; v1 remains on disk as historical evidence. Remove
   the security-note manifest row from a disposable copy and call `build()`:
   no `security-note` record should appear even if its raw file remains. This
   demonstrates complete manifest-driven snapshots; a real downstream index
   must implement replacement explicitly, not append or reuse stale records.
   Solution: `test_complete_replacement_removes_deleted_and_old_version`.
3. **Reject failures rather than silently indexing them.** For each non-`ok`
   row, explain the reason and check eligibility is false. In a disposable
   generated input directory, edit `vpn.md` without updating the manifest
   digest: expect `failed/source_hash_mismatch` and no passages. A missing,
   oversized, or symlink file instead yields `failed/source_read_failed`.
   Reject duplicate IDs, non-local filenames and inconsistent restricted
   audience declarations before extracting. See `test_tamper_missing_symlink_and_size_fail_without_content`,
   `test_manifest_validation_precedes_extraction`, and `test_actual_pypdf_profile`.

`pipeline.build()` is the worked solution used by the CLI and tests. Reports
are local snapshots for inspection; they are not signed, not distributed to
requestors, and deliberately not connected to a retrieval service. No claim
about semantic retrieval, embedding provider compatibility, authentication,
concurrency, or pilot readiness follows from these checks.
