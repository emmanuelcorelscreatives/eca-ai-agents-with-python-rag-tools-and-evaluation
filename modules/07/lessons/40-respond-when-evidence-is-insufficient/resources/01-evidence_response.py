AI Agents with Python: RAG, Tools and Evaluation — Lesson 40: Respond When Evidence Is Insufficient
Resource: evidence_response.py
Purpose: Run three synthetic, deterministic response decisions with Python's standard library.

import json
import sys

# Synthetic examples. Any supplied claim and source ID represent a claim
# already checked against authorized evidence before this function runs.
CASES = {
    "clarify": {
        "question": "How do I request a loaner at my site?",
        "missing_detail": "Which site needs the loaner?",
        "claims": [],
        "unresolved": "The site for the request is unknown.",
        "next_step": "Tell me the site so I can use the relevant instructions.",
    },
    "partial": {
        "question": "For the North site, how do I request a loaner, and when will it be ready?",
        "missing_detail": "",
        "claims": [
            {
                "text": "For the North site, submit a loaner request through the IT portal.",
                "source_id": "loaner-north-01",
            }
        ],
        "unresolved": "The checked guidance does not give a readiness time.",
        "next_step": "Ask the help desk for an availability estimate.",
    },
    "abstain": {
        "question": "Will the company reimburse me for a personally rented laptop?",
        "missing_detail": "",
        "claims": [],
        "unresolved": "The checked guidance does not establish reimbursement eligibility.",
        "next_step": "Ask the help desk to route this question to the policy owner.",
    },
}


def respond(case):
    if case["missing_detail"]:
        return {
            "status": "needs_clarification",
            "answer": "I need your site before I can give the request steps.",
            "sources": [],
            "unresolved": case["unresolved"],
            "next_step": case["missing_detail"],
        }

    if case["claims"]:
        return {
            "status": "partial" if case["unresolved"] else "answered",
            "answer": " ".join(claim["text"] for claim in case["claims"]),
            "sources": [claim["source_id"] for claim in case["claims"]],
            "unresolved": case["unresolved"],
            "next_step": case["next_step"],
        }

    return {
        "status": "abstained",
        "answer": "I can't determine the answer from the checked guidance.",
        "sources": [],
        "unresolved": case["unresolved"],
        "next_step": case["next_step"],
    }


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in CASES:
        raise SystemExit(
            "Usage: python evidence_response.py clarify|partial|abstain"
        )
    print(json.dumps(respond(CASES[sys.argv[1]]), indent=2))


Verified course plan date: 2026-10-23