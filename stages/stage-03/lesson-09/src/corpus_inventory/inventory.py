"""Build a governed inventory and decide what an employee retrieval may use."""

from corpus_inventory.parse import REQUIRED, load_corpus

CONFLICT_PAIRS = (("MFA-NOTE-2025", "VPN-POLICY-2027"),)


def missing_fields(doc: dict) -> list[str]:
    return [field for field in REQUIRED if not doc.get(field)]


def classify(doc: dict) -> dict:
    missing = missing_fields(doc)
    status = doc.get("status") or "missing"
    access = doc.get("access") or "missing"
    reasons = []
    if missing:
        reasons.append("missing " + ", ".join(missing))
    if status == "superseded":
        reasons.append(f"superseded by {doc.get('superseded_by') or 'unknown'}")
    if status == "conflicting":
        reasons.append("conflicts with a current policy")
    if access == "hr":
        reasons.append("restricted to hr")
    eligible = not reasons and status == "current" and access == "employee"
    return {
        "doc_id": doc.get("doc_id") or doc["file"],
        "file": doc["file"],
        "status": status,
        "effective_date": doc.get("effective_date") or "missing",
        "access": access,
        "superseded_by": doc.get("superseded_by") or "",
        "eligible_for_employee": eligible,
        "reasons": reasons,
    }


def build_inventory() -> list[dict]:
    return [classify(doc) for doc in load_corpus()]


def conflicts(rows: list[dict]) -> list[tuple[str, str]]:
    ids = {row["doc_id"] for row in rows}
    return [pair for pair in CONFLICT_PAIRS if pair[0] in ids and pair[1] in ids]
