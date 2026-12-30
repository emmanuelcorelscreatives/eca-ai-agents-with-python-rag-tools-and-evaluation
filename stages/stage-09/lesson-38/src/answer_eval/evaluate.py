"""Score one answer with DeepEval faithfulness and answer relevancy."""

from __future__ import annotations

from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric

from answer_eval.cases import get_case, to_test_case
from answer_eval.judge import LocalJudge

THRESHOLD = 0.75


def score_case(case_id: str) -> dict:
    case = get_case(case_id)
    test_case = to_test_case(case)
    judge = LocalJudge()

    faithfulness = FaithfulnessMetric(
        threshold=THRESHOLD,
        model=judge,
        async_mode=False,
        include_reason=True,
        penalize_ambiguous_claims=True,
    )
    relevancy = AnswerRelevancyMetric(
        threshold=THRESHOLD,
        model=judge,
        async_mode=False,
        include_reason=True,
    )
    faithfulness.measure(test_case, _show_indicator=False)
    relevancy.measure(test_case, _show_indicator=False)
    return {
        "id": case_id,
        "input": case["input"],
        "actual_output": case["actual_output"],
        "retrieval_context": case["retrieval_context"],
        "faithfulness": float(faithfulness.score),
        "faithfulness_success": bool(faithfulness.success),
        "faithfulness_claims": list(faithfulness.claims),
        "faithfulness_truths": list(faithfulness.truths),
        "faithfulness_verdicts": [
            {"verdict": str(item.verdict), "reason": item.reason}
            for item in faithfulness.verdicts
        ],
        "relevancy": float(relevancy.score),
        "relevancy_success": bool(relevancy.success),
        "relevancy_statements": list(relevancy.statements),
        "relevancy_verdicts": [
            {"verdict": str(item.verdict), "reason": item.reason}
            for item in relevancy.verdicts
        ],
    }
