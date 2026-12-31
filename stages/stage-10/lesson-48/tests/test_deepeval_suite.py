"""Real DeepEval test suite using LLMTestCase and assert_test with offline deterministic BaseMetric."""
import pytest
from deepeval import assert_test
from capstone_pilot.eval_suite import (
    CitationGroundingMetric,
    GOLDEN_CASES,
    TicketActionMetric,
    build_llm_test_case,
)


@pytest.mark.parametrize("case_id,question,order_id,expected_citation,expected_action", GOLDEN_CASES)
def test_deepeval_golden_cases(
    case_id: str,
    question: str,
    order_id: str | None,
    expected_citation: str,
    expected_action: str,
) -> None:
    test_case = build_llm_test_case(question, order_id, expected_citation)
    metrics = [
        CitationGroundingMetric(threshold=0.90),
        TicketActionMetric(expected_action=expected_action, threshold=1.0),
    ]
    assert_test(test_case, metrics)
