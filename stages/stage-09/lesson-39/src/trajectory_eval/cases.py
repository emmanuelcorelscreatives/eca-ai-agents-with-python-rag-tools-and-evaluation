"""Load recorded agent trajectories and turn them into DeepEval test cases."""

from __future__ import annotations

import json
from pathlib import Path

from deepeval.test_case import LLMTestCase, ToolCall

DATA = Path(__file__).resolve().parents[2] / "data" / "trajectories.json"


def load_dataset() -> dict:
    return json.loads(DATA.read_text())


def load_cases() -> list[dict]:
    return load_dataset()["cases"]


def get_case(case_id: str) -> dict:
    for case in load_cases():
        if case["id"] == case_id:
            return case
    raise KeyError(case_id)


def _tool(item: dict) -> ToolCall:
    return ToolCall(
        name=item["name"],
        input_parameters=item.get("input_parameters"),
        output=item.get("output"),
    )


def to_test_case(case: dict) -> LLMTestCase:
    dataset = load_dataset()
    called = [_tool(item) for item in case["tools_called"]]
    expected = [_tool(item) for item in dataset["expected_tools"]]
    test_case = LLMTestCase(
        input=dataset["task"],
        actual_output="Trajectory recorded.",
        tools_called=called,
        expected_tools=expected,
    )
    test_case._trace_dict = {
        "input": dataset["task"],
        "reasoning": "My plan is to look up order A-1042, then check the refund policy for order A-1042.",
        "plan": list(dataset["plan"]),
        "tools_called": [
            {
                "name": item["name"],
                "input_parameters": item.get("input_parameters"),
                "output": item.get("output"),
            }
            for item in case["tools_called"]
        ],
    }
    return test_case
