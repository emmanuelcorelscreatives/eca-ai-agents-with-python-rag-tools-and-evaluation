"""Show Lesson 18 structural checks, then verify whether the cited span supports the claim."""

import argparse

from grounded.citations import check_answer, grounded_answer, retrieved_context
from grounded.rewrite import ORIGINAL
from grounded.verify import candidate_cases, verify_citation


def print_answer(record: dict, label: str) -> None:
    print(f"{label} ANSWER: {record['answer']}")
    print(f"{label} CITATION: {record['citation']}")
    print(f"{label} SPAN: {record['span']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--view",
        choices=["grounded", "structural", "verify"],
        required=True,
    )
    parser.add_argument("--role", choices=["employee", "contractor", "admin"], default="contractor")
    parser.add_argument(
        "--case",
        choices=["supported", "log-span", "partial-span", "wifi-span"],
        default="supported",
    )
    args = parser.parse_args()
    context = retrieved_context(args.role)

    if args.view == "grounded":
        print(f"question: {ORIGINAL}")
        record = grounded_answer(context)
        print_answer(record, "GROUNDED")
        report = check_answer(record["answer"], record["citation"], record["span"], context)
        for line in report["checks"]:
            print(line)
        print(f"LESSON 18 RESULT: {report['status']}, {report['reason']}")
        return

    case = candidate_cases()[args.case]
    print(f"question: {ORIGINAL}")
    print(f"case: {args.case}")
    print_answer(case, "CANDIDATE")

    if args.view == "structural":
        report = check_answer(case["answer"], case["citation"], case["span"], context)
        for line in report["checks"]:
            print(line)
        print(f"LESSON 18 RESULT: {report['status']}, {report['reason']}")
        return

    report = verify_citation(case["answer"], case["citation"], case["span"], context)
    for line in report["checks"]:
        print(line)
    print(f"VERIFY RESULT: {report['status']}, {report['reason']}")


if __name__ == "__main__":
    main()
