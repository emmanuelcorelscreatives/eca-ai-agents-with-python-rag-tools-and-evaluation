"""Score one recorded trajectory with DeepEval tool, argument, and plan metrics."""

from __future__ import annotations

from deepeval.metrics import (
    ArgumentCorrectnessMetric,
    PlanAdherenceMetric,
    ToolCorrectnessMetric,
)
from deepeval.test_case import ToolCallParams

from trajectory_eval.cases import get_case, load_dataset, to_test_case
from trajectory_eval.judge import LocalJudge

TOOL_THRESHOLD = 1.0
JUDGE_THRESHOLD = 0.75


def _reason(metric) -> str:
    reason = getattr(metric, "reason", "")
    if isinstance(reason, list):
        text = " ".join(str(item) for item in reason)
    else:
        text = str(reason or "")
    lines = []
    for line in text.splitlines():
        line = line.strip().strip("[]").strip()
        if not line or line.startswith("Tool Selection Reason:"):
            continue
        if line.startswith("Tool Calling Reason:"):
            line = line[len("Tool Calling Reason:"):].strip()
        lines.append(line)
    return " ".join(lines)


def score_case(case_id: str) -> dict:
    case = get_case(case_id)
    dataset = load_dataset()
    test_case = to_test_case(case)
    judge = LocalJudge()

    tool_choice = ToolCorrectnessMetric(
        threshold=TOOL_THRESHOLD,
        model=judge,
        async_mode=False,
        should_consider_ordering=False,
    )
    tool_arguments = ToolCorrectnessMetric(
        threshold=TOOL_THRESHOLD,
        model=judge,
        async_mode=False,
        evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
        should_consider_ordering=True,
    )
    arguments = ArgumentCorrectnessMetric(
        threshold=JUDGE_THRESHOLD,
        model=judge,
        async_mode=False,
        include_reason=True,
    )
    plan = PlanAdherenceMetric(
        threshold=JUDGE_THRESHOLD,
        model=judge,
        async_mode=False,
    )

    tool_choice.measure(test_case, _show_indicator=False)
    tool_arguments.measure(test_case, _show_indicator=False)
    arguments.measure(test_case, _show_indicator=False)
    plan.measure(test_case, _show_indicator=False)

    return {
        "id": case_id,
        "input": dataset["task"],
        "plan": list(dataset["plan"]),
        "expected_tools": dataset["expected_tools"],
        "tools_called": case["tools_called"],
        "tool_choice": float(tool_choice.score),
        "tool_choice_success": bool(tool_choice.success),
        "tool_choice_reason": _reason(tool_choice),
        "tool_arguments": float(tool_arguments.score),
        "tool_arguments_success": bool(tool_arguments.success),
        "tool_arguments_reason": _reason(tool_arguments),
        "argument_correctness": float(arguments.score),
        "argument_success": bool(arguments.success),
        "argument_verdicts": [
            {"verdict": str(item.verdict), "reason": item.reason}
            for item in arguments.verdicts
        ],
        "plan_adherence": float(plan.score),
        "plan_success": bool(plan.success),
        "plan_reason": _reason(plan),
    }
