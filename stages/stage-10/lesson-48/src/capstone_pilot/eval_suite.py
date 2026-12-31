"""DeepEval-style deterministic evaluation suite: faithfulness, relevancy, citation grounding."""
from dataclasses import asdict, dataclass
from capstone_pilot.telemetry import run_traced_request


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    question: str
    order_id: str | None
    expected_citation: str
    expected_action: str


EVAL_CASES: list[EvalCase] = [
    EvalCase("E1", "My broken laptop from ORD-8821 arrived cracked.", "ORD-8821", "POL-204", "awaiting_approval"),
    EvalCase("E2", "What is your 30 day refund window?", None, "POL-101", "not_required"),
    EvalCase("E3", "My damaged monitor from ORD-9150 needs replacement.", "ORD-9150", "POL-204", "awaiting_approval"),
]


def run_deepeval_suite(min_score: float = 0.90) -> dict:
    results = []
    for c in EVAL_CASES:
        res = run_traced_request(c.question, c.order_id)
        citation_ok = c.expected_citation in res["citations"]
        action_ok = res["ticket_action"] == c.expected_action
        grounded = f"[{c.expected_citation}]" in res["answer"]
        score = round((int(citation_ok) + int(action_ok) + int(grounded)) / 3.0, 4)
        results.append({
            "case_id": c.case_id,
            "score": score,
            "passed": score >= min_score,
            "citations": res["citations"],
            "ticket_action": res["ticket_action"],
        })
    avg_score = round(sum(r["score"] for r in results) / len(results), 4)
    return {
        "suite": "deepeval",
        "min_score": min_score,
        "avg_score": avg_score,
        "passed": all(r["passed"] for r in results) and avg_score >= min_score,
        "cases": results,
    }
