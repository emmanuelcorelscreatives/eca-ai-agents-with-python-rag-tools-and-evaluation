"""Real DeepEval deterministic BaseMetric subclasses for offline CI evaluation (no paid judge model)."""
from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase
from capstone_pilot.telemetry import run_traced_request


class CitationGroundingMetric(BaseMetric):
    """Checks that the expected policy citation appears in retrieval context and inline in the answer."""

    def __init__(self, threshold: float = 0.90) -> None:
        self.threshold = threshold
        self.score = 0.0
        self.reason = ""
        self.success = False

    def measure(self, test_case: LLMTestCase) -> float:
        expected = test_case.expected_output or ""
        actual = test_case.actual_output or ""
        ctx = test_case.retrieval_context or []
        in_ctx = any(expected in item for item in ctx)
        in_ans = f"[{expected}]" in actual
        self.score = round((int(in_ctx) + int(in_ans)) / 2.0, 4)
        self.success = self.score >= self.threshold
        self.reason = f"expected={expected} in_ctx={in_ctx} in_ans={in_ans}"
        return self.score

    async def a_measure(self, test_case: LLMTestCase) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self) -> str:
        return "Citation Grounding (Deterministic)"


class TicketActionMetric(BaseMetric):
    """Checks that the agent emits the exact expected HITL or blocked ticket action."""

    def __init__(self, expected_action: str, threshold: float = 1.0) -> None:
        self.expected_action = expected_action
        self.threshold = threshold
        self.score = 0.0
        self.reason = ""
        self.success = False

    def measure(self, test_case: LLMTestCase) -> float:
        actual = test_case.actual_output or ""
        ok = f"status={self.expected_action}" in actual
        self.score = 1.0 if ok else 0.0
        self.success = self.score >= self.threshold
        self.reason = f"expected status={self.expected_action}, ok={ok}"
        return self.score

    async def a_measure(self, test_case: LLMTestCase) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self) -> str:
        return "Ticket Action Gate (Deterministic)"


GOLDEN_CASES = [
    ("E1", "My broken laptop from ORD-8821 arrived cracked.", "ORD-8821", "POL-204", "awaiting_approval"),
    ("E2", "What is your 30 day refund window?", None, "POL-101", "not_required"),
    ("E3", "My damaged monitor from ORD-9150 needs replacement.", "ORD-9150", "POL-204", "awaiting_approval"),
]


def build_llm_test_case(question: str, order_id: str | None, expected_citation: str) -> LLMTestCase:
    res = run_traced_request(question, order_id)
    return LLMTestCase(
        input=question,
        actual_output=res["answer"],
        expected_output=expected_citation,
        retrieval_context=res["citations"],
    )


def run_deepeval_suite(min_score: float = 0.90) -> dict:
    results = []
    for cid, q, oid, exp_cit, exp_act in GOLDEN_CASES:
        tc = build_llm_test_case(q, oid, exp_cit)
        m_cit = CitationGroundingMetric(threshold=min_score)
        m_act = TicketActionMetric(expected_action=exp_act, threshold=1.0)
        s_cit = m_cit.measure(tc)
        s_act = m_act.measure(tc)
        score = round((s_cit + s_act) / 2.0, 4)
        results.append({
            "case_id": cid,
            "score": score,
            "passed": m_cit.is_successful() and m_act.is_successful(),
            "citations": tc.retrieval_context,
            "ticket_action": exp_act if m_act.is_successful() else "mismatch",
        })
    avg_score = round(sum(r["score"] for r in results) / len(results), 4)
    return {
        "suite": "deepeval",
        "min_score": min_score,
        "avg_score": avg_score,
        "passed": all(r["passed"] for r in results) and avg_score >= min_score,
        "cases": results,
    }
