AI Agents with Python: RAG, Tools and Evaluation — Lesson 83: Plan Rollback and Corpus Changes
Resource: release_gate.py
Purpose: Runnable, synthetic pre-promotion compatibility and current-permission checks. Run from the directory containing both supplied files with python release_gate.py.

import json
from pathlib import Path

RELEASES = json.loads(Path("releases.json").read_text(encoding="utf-8"))

# Synthetic snapshot metadata, not vector data or an authentication service.
SNAPSHOTS = {
    "snap-a": {
        "reader_format": 2,
        "embedding_config": "e1",
        "dimensions": 4,
        "docs": {"policy-7": 1, "private-2": 1},
    },
    "snap-b": {
        "reader_format": 2,
        "embedding_config": "e1",
        "dimensions": 4,
        "docs": {"policy-7": 2, "private-2": 1},
    },
}

# Stand-in for a trusted, current source and permission registry.
CURRENT = {
    "policy-7": {"version": 2, "scopes": {"staff", "support"}},
    "private-2": {"version": 1, "scopes": {"support"}},
}

APP_FORMATS = {"1.4": {2}, "1.5": {2}}
EMBEDDING_CONFIG = "e1"
DIMENSIONS = 4


def check(release):
    snapshot = SNAPSHOTS.get(release["snapshot"])
    if snapshot is None:
        return ["unknown snapshot"]
    errors = []
    if snapshot["reader_format"] not in APP_FORMATS.get(release["app"], set()):
        errors.append("unsupported reader format")
    if snapshot["embedding_config"] != EMBEDDING_CONFIG:
        errors.append("embedding configuration mismatch")
    if snapshot["dimensions"] != DIMENSIONS:
        errors.append("vector size mismatch")
    for doc_id, version in snapshot["docs"].items():
        if doc_id not in CURRENT or CURRENT[doc_id]["version"] != version:
            errors.append(f"{doc_id} version mismatch")
    return errors


def can_read(release, doc_id, trusted_scope):
    """Example request-time guard; trusted_scope must come from authentication."""
    snapshot = SNAPSHOTS[release["snapshot"]]
    current = CURRENT.get(doc_id)
    return bool(
        current
        and snapshot["docs"].get(doc_id) == current["version"]
        and trusted_scope in current["scopes"]
    )


if __name__ == "__main__":
    assert check(RELEASES["stable"]) == ["policy-7 version mismatch"]
    assert check(RELEASES["candidate"]) == []
    assert check(RELEASES["rollback"]) == []
    assert not can_read(RELEASES["stable"], "policy-7", "staff")
    assert not can_read(RELEASES["rollback"], "private-2", "staff")
    assert can_read(RELEASES["rollback"], "private-2", "support")
    print("Synthetic compatibility and access checks passed")


Verified course plan date: 2026-10-23