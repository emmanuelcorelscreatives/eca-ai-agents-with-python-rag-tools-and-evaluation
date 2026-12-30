from deepeval.metrics import ToolCorrectnessMetric
from deepeval.test_case import ToolCallParams

from trajectory_eval.cases import get_case, load_cases, to_test_case
from trajectory_eval.evaluate import score_case
from trajectory_eval.judge import LocalJudge


def test_trajectory_set_has_four_cases():
    assert [case["id"] for case in load_cases()] == [
        "aligned",
        "wrong-tool",
        "wrong-argument",
        "wrong-order",
    ]


def test_aligned_trajectory_passes_tool_argument_and_plan_checks():
    row = score_case("aligned")
    assert row["tool_choice"] == 1.0
    assert row["tool_arguments"] == 1.0
    assert row["argument_correctness"] == 1.0
    assert row["plan_adherence"] == 1.0
    assert row["tool_choice_success"] is True
    assert row["tool_arguments_success"] is True
    assert row["argument_success"] is True
    assert row["plan_success"] is True


def test_wrong_tool_fails_tool_choice_but_keeps_matching_arguments():
    row = score_case("wrong-tool")
    assert row["tool_choice"] == 0.5
    assert row["tool_choice_success"] is False
    assert row["argument_correctness"] == 1.0
    assert row["plan_adherence"] == 0.25
    assert row["plan_success"] is False


def test_wrong_argument_keeps_tool_names_but_fails_argument_checks():
    row = score_case("wrong-argument")
    assert row["tool_choice"] == 1.0
    assert row["tool_arguments"] == 0.25
    assert row["tool_arguments_success"] is False
    assert row["argument_correctness"] == 0.0
    assert row["argument_success"] is False
    assert [item["verdict"] for item in row["argument_verdicts"]] == ["no", "no"]
    assert row["plan_adherence"] == 0.5
    assert row["plan_success"] is False


def test_wrong_order_passes_tool_choice_and_fails_ordered_plan():
    row = score_case("wrong-order")
    assert row["tool_choice"] == 1.0
    assert row["tool_arguments"] == 0.5
    assert row["tool_arguments_success"] is False
    assert row["argument_correctness"] == 1.0
    assert row["plan_adherence"] == 0.0
    assert row["plan_success"] is False


def test_deepeval_tool_correctness_runs_inside_pytest():
    case = to_test_case(get_case("aligned"))
    metric = ToolCorrectnessMetric(
        threshold=1.0,
        model=LocalJudge(),
        async_mode=False,
        evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
        should_consider_ordering=True,
    )
    assert metric.measure(case, _show_indicator=False) >= metric.threshold
