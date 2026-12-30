"""Automated citation verification for unsupported claims.

Lesson 18 checked that a citation names a retrieved chunk and an exact span,
and that the answer equals that span. A citation can pass those checks and
still fail to support the claim.

This verifier runs the Lesson 18 checks first. If they pass, it asks whether
the cited span actually supports the contractor question.

The contractor asks: Can a contractor borrow a spare computer?
The loaner rule supports that question only when the span includes both
the loaner laptop and the condition: only after signing equipment forms.

A span that only says requests are logged does not support the claim.
A partial span that quotes the loaner laptop but drops the condition
does not support the claim either.

The verifier in this lab is deterministic. It does not call a language model.
Lesson 20 handles conflicting policies, ambiguous queries, and abstention.
"""

from __future__ import annotations

from grounded.citations import check_answer, retrieved_context
from grounded.rewrite import ORIGINAL

POLICY = "Temporary workers receive loaner laptops only after signing equipment forms."
LOG = "Contractor requests for a spare computer are logged by the help desk."
PARTIAL = "Temporary workers receive loaner laptops"

REQUIRED_SUPPORT = (
    "loaner laptops",
    "only after signing equipment forms",
)


def candidate_cases() -> dict[str, dict]:
    return {
        "supported": {
            "answer": POLICY,
            "citation": "[laptop-loaner:0-76]",
            "span": POLICY,
        },
        "log-span": {
            "answer": LOG,
            "citation": "[laptop-request-log:0-69]",
            "span": LOG,
        },
        "partial-span": {
            "answer": PARTIAL,
            "citation": "[laptop-loaner:0-40]",
            "span": PARTIAL,
        },
        "wifi-span": {
            "answer": "A visitor is placed on the guest network and is not admitted to the employee wireless network.",
            "citation": "[wifi-visitor:0-94]",
            "span": "A visitor is placed on the guest network and is not admitted to the employee wireless network.",
        },
    }


def support_gaps(span: str) -> list[str]:
    missing = []
    for phrase in REQUIRED_SUPPORT:
        if phrase not in span:
            missing.append(phrase)
    return missing


def verify_citation(answer: str, citation: str, span: str, context: list[dict]) -> dict:
    structural = check_answer(answer, citation, span, context)
    result = {
        "question": ORIGINAL,
        "answer": answer,
        "citation": citation,
        "span": span,
        "checks": list(structural["checks"]),
        "status": "rejected",
        "reason": structural["reason"],
        "structural_status": structural["status"],
    }
    if structural["status"] != "grounded":
        result["checks"].append("VERIFY structural: Lesson 18 checks rejected this citation")
        return result

    result["checks"].append("VERIFY structural: Lesson 18 checks passed")
    missing = support_gaps(span)
    if missing:
        result["checks"].append(
            "VERIFY support: cited span does not support the claim"
        )
        for phrase in missing:
            result["checks"].append(f"  missing from cited span: {phrase}")
        result["reason"] = "cited span does not support the claim"
        return result

    result["checks"].append(
        "VERIFY support: cited span states the loaner rule and the equipment-form condition"
    )
    result["status"] = "supported"
    result["reason"] = "citation supports the claim"
    return result
