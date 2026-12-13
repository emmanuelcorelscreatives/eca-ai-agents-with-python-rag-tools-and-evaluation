AI Agents with Python: RAG, Tools and Evaluation — Lesson 22: Handle Duplicates and Stale Policies
Resource: dedupe_demo.py
Purpose: Self-contained Python demonstration that creates synthetic policy files, flags exact copies and supported supersession, retains unresolved versions, and writes a traceable JSON manifest.

Save as dedupe_demo.py and run: python dedupe_demo.py
To add an unlinked later edition, run: python dedupe_demo.py --unlinked

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "sample_corpus"
CORPUS.mkdir(exist_ok=True)

specs = [
    {
        "record_id": "leave-2025", "doc_id": "leave-policy",
        "owner": "People Operations", "version": "2025-01",
        "effective_date": "2025-01-01", "supersedes": None,
        "path": "sample_corpus/leave-2025.txt",
        "content": b"Annual leave requests require manager approval.\n",
    },
    {
        "record_id": "leave-2026", "doc_id": "leave-policy",
        "owner": "People Operations", "version": "2026-01",
        "effective_date": "2026-01-01", "supersedes": "leave-2025",
        "path": "sample_corpus/leave-2026.txt",
        "content": b"Annual leave requests require manager approval and HR review.\n",
    },
    {
        "record_id": "leave-copy", "doc_id": "leave-policy",
        "owner": "People Operations", "version": "2026-01",
        "effective_date": "2026-01-01", "supersedes": "leave-2025",
        "path": "sample_corpus/leave-copy.txt",
        "content": b"Annual leave requests require manager approval and HR review.\n",
    },
]

if "--unlinked" in sys.argv:
    specs.append({
        "record_id": "leave-draft", "doc_id": "leave-policy",
        "owner": "People Operations", "version": "2026-02",
        "effective_date": "2026-02-01", "supersedes": None,
        "path": "sample_corpus/leave-draft.txt",
        "content": b"Annual leave requests require HR approval.\n",
    })

rows = []
for spec in specs:
    row = {key: value for key, value in spec.items() if key != "content"}
    (ROOT / row["path"]).write_bytes(spec["content"])
    row["sha256"] = hashlib.sha256(
        (ROOT / row["path"]).read_bytes()
    ).hexdigest()
    row["status"] = "current_candidate"
    rows.append(row)

seen = {}
canonical = []
for row in rows:
    key = (row["doc_id"], row["version"], row["sha256"])
    if key in seen:
        row["status"] = "duplicate_copy"
        row["duplicate_of"] = seen[key]["record_id"]
    else:
        seen[key] = row
        canonical.append(row)

# A claimed version containing different bytes is ambiguous.
by_version = {}
for row in canonical:
    key = (row["doc_id"], row["version"])
    if key in by_version and row["sha256"] != by_version[key]["sha256"]:
        row["status"] = "needs_review"
        by_version[key]["status"] = "needs_review"
    else:
        by_version[key] = row

by_id = {row["record_id"]: row for row in canonical}
for row in canonical:
    predecessor_id = row["supersedes"]
    if predecessor_id is None:
        continue
    previous = by_id.get(predecessor_id)
    valid = (
        previous is not None
        and previous["doc_id"] == row["doc_id"]
        and previous["version"] != row["version"]
        and date.fromisoformat(previous["effective_date"])
            < date.fromisoformat(row["effective_date"])
    )
    if not valid:
        row["status"] = "needs_review"
    elif row["status"] != "needs_review" and previous["status"] != "needs_review":
        previous["status"] = "superseded"

# More than one unreplaced edition leaves the policy history unresolved.
for doc_id in {row["doc_id"] for row in canonical}:
    unresolved = [
        row for row in canonical
        if row["doc_id"] == doc_id
        and row["status"] in {"current_candidate", "needs_review"}
    ]
    if len(unresolved) > 1:
        for row in unresolved:
            row["status"] = "needs_review"

(ROOT / "corpus_manifest.json").write_text(
    json.dumps(rows, indent=2) + "\n", encoding="utf-8"
)
for row in rows:
    print(f'{row["record_id"]:14} {row["status"]:18} '
          f'{row.get("duplicate_of", "-")}')


Verified course plan date: 2026-10-23