#!/usr/bin/env python3
"""Append Lesson 12 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-03/lesson-12"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson12")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True)
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 12: Milestone 1 — Building a Verified Corpus Manifest & Reproducible Ingestion Pipeline

Folder: `stages/stage-03/lesson-12/`

Lesson 9 inventoried the corpus and held back stale, conflicting, restricted, and unlabeled documents. Lesson 10 kept headings and source locations. Lesson 11 kept each rule whole and prepended that context. This milestone records what was ingested, and it records enough metadata to prove it later. A naive manifest lists file names and stores no hash, no version, and no access label. The verified manifest stores a hash, a version, a status, and an access label for every document, keeps held-back rows with their reasons, and produces the same manifest hash on a second run.

### Setup

```bash
cd stages/stage-03/lesson-12
uv sync
```

### Failure first: the naive manifest

{block('naive/naive_manifest.py', 'python')}

The naive script lists every markdown file in `corpus` and sorts the names. Sorting makes the printed order stable, but a stable order is not a verification. For each name it prints `NAIVE ENTRY`, the file name, and `listed, no hash, no version, no access`. It never opens the file, so it never reads the header and never hashes the bytes. Without opening the file, a later swap of the 2024 VPN guide can keep the same file name and the listing will not notice.

```bash
uv run python naive/naive_manifest.py
```

{out('uv run python naive/naive_manifest.py')}

It prints `files: 6`. All six files are listed, including the superseded 2024 guide, the conflicting MFA note, the restricted HR note, and the unlabeled printer draft. The last line says a file listing cannot prove which version was ingested or who may read it.

### A document header

{block('corpus/VPN-POLICY-2027.md', 'markdown', 1, 9)}

The header is the source of the version, the status, and the access label. `VPN-POLICY-2027` is version `2027.1`, status `current`, and access `employee`. The manifest copies those labels. It does not invent them.

### Reading the header and hashing, line by line

{block('src/corpus_manifest/manifest.py', 'python', 11, 44)}

`parse_header` checks whether the text starts with three dashes. If it does not, there is no header, and the whole text is the body. Without that check, a file with no header would be split on dashes that belong to the content. The text is split on the dash lines at most twice, so a dash line inside the body is not treated as the end of the header. Each header line is split on the first colon, because a title can contain a colon. The key and the value are stripped. An empty value stays empty. If the parser guessed a status, an unlabeled draft could be recorded as current.

`sha256_text` encodes the text as UTF-8 and returns the SHA-256 hex digest. UTF-8 is named explicitly, because the default encoding can differ between machines, and a different encoding would change the hash of the same file.

`classify` starts with an empty reason list. It collects each required field whose value is empty. `REQUIRED` lists `doc_id`, `title`, `version`, `effective_date`, `status`, and `access`. If status is empty, status becomes `missing`. If access is empty, access becomes `missing`. A superseded status adds `superseded by` and the replacement id. A conflicting status adds `conflicts with a current policy`. An `hr` access label adds `restricted to hr`. Line 43 is the eligibility rule: eligible is true only when reasons is empty, status is `current`, and access is `employee`. Without the access check, a current HR note would be included. Without the reasons check, a document with a missing date could still look current.

### Building the manifest, line by line

{block('src/corpus_manifest/manifest.py', 'python', 47, 80)}

`build_manifest` starts with an empty document list. It walks the folder in sorted order. The sort is why the row order does not depend on the order the operating system happens to list the files. A file that is not markdown is skipped, so a stray file cannot become a document row. The whole file is read, then `parse_header` separates the labels from the body.

The file hash is taken from the raw text, not from the body alone. If only the body were hashed, someone could change the access label and the hash would stay the same. The body hash is stored as well, so the content can be compared on its own. The row keeps the version, the effective date, the status, the access label, both hashes, the eligibility flag, and the reasons.

`included` counts the eligible rows. `held` counts the rest. The manifest records the pipeline name, the pipeline version, and those counts. The canonical JSON sorts the keys and removes extra spaces. Without sorted keys, the same dictionary could serialize in a different key order and produce a different hash. The manifest hash is the SHA-256 of that canonical text, and it is added after the canonical text is built. If the hash were included in the text being hashed, the hash would depend on itself.

### The verified manifest

```bash
uv run python -m corpus_manifest.demo --view all
uv run python -m corpus_manifest.demo --view included
uv run python -m corpus_manifest.demo --view held
```

{out('uv run python -m corpus_manifest.demo --view all')}

It prints `documents: 6`, `included: 2`, and `held back: 4`. `HR-NOTE-RESTRICTED` is held back because it is restricted to hr. `MFA-NOTE-2025` is held back because it conflicts with a current policy. `PRINTER-NOTE-DRAFT` is held back because `effective_date`, `status`, and `access` are missing. `VPN-GUIDE-2024` is held back because it is superseded by `VPN-POLICY-2027`. `VPN-POLICY-2027` and `WIFI-GUIDE-2027` are included. Each row prints the first 12 characters of its file hash. The last line prints the manifest hash.

{out('uv run python -m corpus_manifest.demo --view included')}

The counts still describe the whole manifest. The rows shown are only the included documents.

{out('uv run python -m corpus_manifest.demo --view held')}

The held-back rows stay in the manifest. They are not deleted. A later audit can see that the superseded guide was present and was held back, instead of wondering whether the file was never found.

### Write, verify, and inspect the manifest

```bash
uv run python -m corpus_manifest.demo --view verify
```

{out('uv run python -m corpus_manifest.demo --view verify')}

The verify view writes `out/manifest.json` and checks it. A second run, with the corpus unchanged, prints the same manifest hash.

{block('src/corpus_manifest/manifest.py', 'python', 83, 106)}

`write_manifest` creates the output folder if it is missing, and it writes indented JSON with sorted keys and a final newline. Sorted keys keep the written file stable. `verify_manifest` copies the manifest without the stored manifest hash, rebuilds the canonical JSON, and hashes it. If that hash differs from the stored hash, the manifest contents changed after it was written. Then it hashes each markdown file again. If a file is missing from the manifest, it records that. If the current hash differs from the stored file hash, it records that the file hash changed.

```bash
nl -ba out/manifest.json | sed -n "1,24p"
```

{out('nl -ba out/manifest.json | sed -n "1,24p"')}

The keys are sorted. The first document is `HR-NOTE-RESTRICTED`, access `hr`, eligible false, and the reason is `restricted to hr`.

### Tests

```bash
uv run pytest -v
```

{out('uv run pytest -v')}

Ten checks pass. They lock the document count, the two included documents, the four held-back reasons, the 64-character hashes, reproducibility of the manifest hash, and verification of the unchanged corpus.

### File listing vs. verified manifest

| Case | Naive listing | Verified manifest |
|---|---|---|
| File changed, name unchanged | Listing looks the same | File hash changes |
| Access label changed | Not recorded | Whole-file hash changes, and the access label is stored |
| Superseded 2024 guide | Listed with no status | Held back, superseded by VPN-POLICY-2027 |
| Restricted HR note | Listed with no access label | Held back, restricted to hr |
| Second run | Order is stable, contents are unproven | Same manifest hash |

A hash proves that the bytes are the same. It does not prove that the labels are correct. If a superseded policy is labeled current, the hash will faithfully record the wrong label. Do not put a timestamp in the hashed manifest if two runs of the same corpus must match.
"""

md = MD.read_text()
marker = "\n## Lesson 12:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 and 11.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 and 12.",
)
link = "- [Lesson 12: Milestone 1 — Building a Verified Corpus Manifest & Reproducible Ingestion Pipeline](#lesson-12-milestone-1--building-a-verified-corpus-manifest--reproducible-ingestion-pipeline)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 11:")][0]
    md = md.replace(anchor, anchor + "\n" + link)
MD.write_text(md)

css = """
@page { size: A4; margin: 14mm 13mm; }
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111827; }
h1 { font-size: 24pt; color: #0b3b8c; margin-bottom: 4px; }
h2 { font-size: 16pt; color: #0b3b8c; border-bottom: 2px solid #0b3b8c; padding-bottom: 3px; margin-top: 26px; }
h3 { font-size: 12.5pt; color: #0f4c81; margin-top: 18px; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; background: #f1f5f9; padding: 0 3px; border-radius: 3px; }
pre { background: #f6f8fb; border: 1px solid #d6dee8; border-radius: 6px; padding: 8px 10px; white-space: pre-wrap; word-break: break-word; }
pre code { background: none; padding: 0; font-size: 8.6pt; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 9.3pt; }
th, td { border: 1px solid #cbd5e1; padding: 4px 6px; vertical-align: top; text-align: left; }
th { background: #e8eef7; }
"""
body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc"])
hp = BUILD / "guide_render.html"
hp.write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>AI Agents with Python 2027: Commands, Code &amp; Line-by-Line Explanation Guide</title><style>{css}</style></head><body>{body}</body></html>")
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={PDF}", hp.as_uri()], check=True, capture_output=True)
print("guide rebuilt", PDF)
PY = None
