"""Print answer cases and DeepEval scores."""

from __future__ import annotations

import argparse

from answer_eval.cases import get_case, load_cases
from answer_eval.evaluate import score_case


def show_answers() -> None:
    cases = load_cases()
    print("ANSWER CASES:", len(cases))
    for case in cases:
        print(f"CASE {case['id']}")
        print(f"  QUESTION: {case['input']}")
        print(f"  CONTEXT: {' '.join(case['retrieval_context'])}")
        print(f"  ANSWER: {case['actual_output']}")


def show_score(case_id: str) -> None:
    row = score_case(case_id)
    label = case_id.upper()
    print(f"{label} QUESTION: {row['input']}")
    print(f"{label} CONTEXT: {' '.join(row['retrieval_context'])}")
    print(f"{label} ANSWER: {row['actual_output']}")
    print(f"{label} TRUTHS: {' | '.join(row['faithfulness_truths'])}")
    print(f"{label} CLAIMS: {' | '.join(row['faithfulness_claims'])}")
    for index, verdict in enumerate(row["faithfulness_verdicts"], start=1):
        reason = verdict["reason"] or "supported"
        print(f"{label} FAITHFULNESS VERDICT {index}: {verdict['verdict']} ({reason})")
    print(f"{label} FAITHFULNESS: {row['faithfulness']:.4f}")
    print(f"{label} FAITHFULNESS PASS: {row['faithfulness_success']}")
    print(f"{label} STATEMENTS: {' | '.join(row['relevancy_statements'])}")
    for index, verdict in enumerate(row["relevancy_verdicts"], start=1):
        reason = verdict["reason"] or "relevant"
        print(f"{label} RELEVANCY VERDICT {index}: {verdict['verdict']} ({reason})")
    print(f"{label} ANSWER RELEVANCY: {row['relevancy']:.4f}")
    print(f"{label} ANSWER RELEVANCY PASS: {row['relevancy_success']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    args = parser.parse_args()
    if args.case == "answers":
        show_answers()
        return
    get_case(args.case)
    show_score(args.case)


if __name__ == "__main__":
    main()
