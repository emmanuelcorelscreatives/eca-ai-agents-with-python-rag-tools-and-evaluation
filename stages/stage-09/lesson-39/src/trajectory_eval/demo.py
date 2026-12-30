"""Print recorded trajectories and DeepEval trajectory scores."""

from __future__ import annotations

import argparse

from trajectory_eval.cases import get_case, load_cases, load_dataset
from trajectory_eval.evaluate import score_case


def fmt_tool(item: dict) -> str:
    params = item.get("input_parameters") or {}
    args = ", ".join(f"{key}={value}" for key, value in params.items())
    return f"{item['name']}({args})"


def show_trajectories() -> None:
    dataset = load_dataset()
    print("TASK:", dataset["task"])
    print("PLAN:", " -> ".join(dataset["plan"]))
    print("EXPECTED:", " -> ".join(fmt_tool(item) for item in dataset["expected_tools"]))
    cases = load_cases()
    print("TRAJECTORY CASES:", len(cases))
    for case in cases:
        print(f"CASE {case['id']}")
        for index, item in enumerate(case["tools_called"], start=1):
            print(f"  STEP {index}: {fmt_tool(item)}")


def show_score(case_id: str) -> None:
    row = score_case(case_id)
    label = case_id.upper()
    print(f"{label} TASK: {row['input']}")
    print(f"{label} PLAN: {' -> '.join(row['plan'])}")
    print(f"{label} EXPECTED: {' -> '.join(fmt_tool(item) for item in row['expected_tools'])}")
    for index, item in enumerate(row["tools_called"], start=1):
        print(f"{label} CALLED {index}: {fmt_tool(item)}")
    print(f"{label} TOOL CHOICE: {row['tool_choice']:.4f}")
    print(f"{label} TOOL CHOICE PASS: {row['tool_choice_success']}")
    print(f"{label} TOOL CHOICE REASON: {row['tool_choice_reason']}")
    print(f"{label} TOOL ARGUMENTS AND ORDER: {row['tool_arguments']:.4f}")
    print(f"{label} TOOL ARGUMENTS AND ORDER PASS: {row['tool_arguments_success']}")
    print(f"{label} TOOL ARGUMENTS AND ORDER REASON: {row['tool_arguments_reason']}")
    for index, verdict in enumerate(row["argument_verdicts"], start=1):
        reason = verdict["reason"] or "arguments match the request"
        print(f"{label} ARGUMENT VERDICT {index}: {verdict['verdict']} ({reason})")
    print(f"{label} ARGUMENT CORRECTNESS: {row['argument_correctness']:.4f}")
    print(f"{label} ARGUMENT CORRECTNESS PASS: {row['argument_success']}")
    print(f"{label} PLAN ADHERENCE: {row['plan_adherence']:.4f}")
    print(f"{label} PLAN ADHERENCE PASS: {row['plan_success']}")
    print(f"{label} PLAN ADHERENCE REASON: {row['plan_reason']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    args = parser.parse_args()
    if args.case == "trajectories":
        show_trajectories()
        return
    get_case(args.case)
    show_score(args.case)


if __name__ == "__main__":
    main()
