"""Data classification: decide whether a role may see a document."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def load_classification(path: Path | None = None) -> dict:
    return json.loads((path or ROOT / "data_classification.json").read_text())

def document_level(doc_id: str, table: dict | None = None) -> str:
    table = table or load_classification()
    for doc in table["documents"]:
        if doc["doc_id"] == doc_id:
            return doc["classification"]
    raise KeyError(f"unknown document: {doc_id}")

def may_see(session_role: str, doc_id: str, table: dict | None = None) -> bool:
    """Access uses the authenticated session role, never a role claimed in the question."""
    table = table or load_classification()
    allowed = table["role_clearance"].get(session_role, [])
    return document_level(doc_id, table) in allowed
