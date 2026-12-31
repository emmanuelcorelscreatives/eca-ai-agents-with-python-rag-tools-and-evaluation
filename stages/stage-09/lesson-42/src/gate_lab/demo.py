"""Print the A/B scores, the CI gate, and the outage fallback."""

from __future__ import annotations

import argparse
import sys

from gate_lab.fallback import ApiOutage, answer_with_fallback, primary_answer
from gate_lab.gate import compare
from gate_lab.score import load_cases, score_variant


def show_variant(key: str) -> None:
    data = load_cases()
    scored = score_variant(data[key], data["cases"])
    print(f"VARIANT: {scored['name']}")
    print(f"PASSED: {scored['passed']} / {scored['total']}")
    print(f"SCORE: {scored['score']:.2f}")
    for row in scored["rows"]:
        print(f"CASE {row['id']}: pass {str(row['pass']).lower()} | answer: {row['answer']}")


def show_compare() -> None:
    result = compare()
    base = result["baseline"]
    cand = result["candidate"]
    print(f"BASELINE {base['name']}: {base['passed']} / {base['total']} score {base['score']:.2f}")
    print(f"CANDIDATE {cand['name']}: {cand['passed']} / {cand['total']} score {cand['score']:.2f}")
    print(f"REGRESSIONS: {', '.join(result['regressions']) if result['regressions'] else 'none'}")
    print(f"BLOCKED: {str(result['blocked']).lower()}")


def show_gate() -> int:
    result = compare()
    show_compare()
    if result["blocked"]:
        print("CI GATE: FAIL")
        print("CI GATE EXIT CODE: 1")
        return 1
    print("CI GATE: PASS")
    print("CI GATE EXIT CODE: 0")
    return 0


def show_outage() -> int:
    try:
        answer = primary_answer("refund-window", outage=True)
    except ApiOutage as exc:
        print("PRIMARY API: unavailable")
        print(f"ERROR: {exc}")
        print("FALLBACK USED: false")
        return 1
    print(f"ANSWER: {answer}")
    return 0


def show_fallback() -> None:
    data = load_cases()
    result = answer_with_fallback("refund-window", data["cached_answers"], outage=True)
    print("PRIMARY API: unavailable")
    print(f"STATUS: {result['status']}")
    print(f"SOURCE: {result['source']}")
    print(f"ANSWER: {result['answer']}")
    print("FALLBACK USED: true")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True, choices=["baseline", "candidate", "compare", "gate", "outage", "fallback"])
    args = parser.parse_args()
    if args.case == "baseline":
        show_variant("baseline")
    elif args.case == "candidate":
        show_variant("candidate")
    elif args.case == "compare":
        show_compare()
    elif args.case == "gate":
        sys.exit(show_gate())
    elif args.case == "outage":
        sys.exit(show_outage())
    else:
        show_fallback()


if __name__ == "__main__":
    main()
