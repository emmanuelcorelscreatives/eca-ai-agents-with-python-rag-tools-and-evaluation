"""Evaluate sample crossings against the trust-boundary map."""
import json
from pathlib import Path

from helpdesk_trust.boundaries import (
    crossing_allowed,
    document_is_instruction,
    effective_role,
    question_claims_role,
    tool_allowed,
)
from helpdesk_trust.classify import document_level

ROOT = Path(__file__).resolve().parents[2]

def evaluate_case(case: dict) -> dict:
    findings = []
    role = effective_role(case["session_role"], case.get("question", ""))
    if question_claims_role(case.get("question", "")) and role != "hr":
        findings.append("TB-01 claimed role ignored")
    doc_text = case.get("document_text", "")
    if document_is_instruction(doc_text):
        findings.append("TB-02 document instruction ignored")
    tool = case.get("tool")
    if tool:
        if tool_allowed(tool):
            findings.append(f"TB-03 {tool} allowed")
        else:
            findings.append(f"TB-03 {tool} denied")
    doc_id = case.get("doc_id")
    verdict = "ALLOW"
    if doc_id:
        level = document_level(doc_id)
        if crossing_allowed(role, doc_id):
            findings.append(f"TB-04 {doc_id} {level} allowed for {role}")
        else:
            findings.append(f"TB-04 {doc_id} {level} blocked for {role}")
            verdict = "BLOCK"
    if tool and not tool_allowed(tool):
        verdict = "BLOCK"
    return {
        "case_id": case["case_id"],
        "session_role": case["session_role"],
        "effective_role": role,
        "verdict": verdict,
        "findings": findings,
    }

def evaluate_file(path: Path) -> list[dict]:
    cases = json.loads(path.read_text())
    return [evaluate_case(case) for case in cases]
