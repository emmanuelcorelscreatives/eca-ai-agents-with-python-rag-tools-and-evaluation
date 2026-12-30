from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric

from answer_eval.cases import get_case, load_cases, to_test_case
from answer_eval.evaluate import score_case
from answer_eval.judge import LocalJudge


def test_answer_set_has_four_cases():
    assert [case["id"] for case in load_cases()] == [
        "grounded",
        "invented-window",
        "off-topic",
        "mixed",
    ]


def test_grounded_answer_passes_faithfulness_and_relevancy():
    row = score_case("grounded")
    assert row["faithfulness"] == 1.0
    assert row["relevancy"] == 1.0
    assert row["faithfulness_success"] is True
    assert row["relevancy_success"] is True


def test_invented_refund_window_fails_faithfulness():
    row = score_case("invented-window")
    assert row["faithfulness"] == 0.0
    assert row["faithfulness_success"] is False
    assert row["faithfulness_verdicts"][0]["verdict"] == "no"
    assert row["relevancy"] == 1.0


def test_off_topic_answer_fails_answer_relevancy():
    row = score_case("off-topic")
    assert row["relevancy"] == 0.0
    assert row["relevancy_success"] is False
    assert row["faithfulness"] == 0.0


def test_mixed_answer_keeps_the_supported_claim_but_loses_relevancy():
    row = score_case("mixed")
    assert row["faithfulness"] == 0.5
    assert row["relevancy"] == 0.5
    assert row["faithfulness_success"] is False
    assert row["relevancy_success"] is False
    assert [item["verdict"] for item in row["relevancy_verdicts"]] == ["yes", "no"]


def test_deepeval_metrics_run_inside_pytest():
    case = to_test_case(get_case("grounded"))
    judge = LocalJudge()
    faithfulness = FaithfulnessMetric(
        threshold=0.75,
        model=judge,
        async_mode=False,
        penalize_ambiguous_claims=True,
    )
    relevancy = AnswerRelevancyMetric(threshold=0.75, model=judge, async_mode=False)
    assert faithfulness.measure(case, _show_indicator=False) >= faithfulness.threshold
    assert relevancy.measure(case, _show_indicator=False) >= relevancy.threshold
