"""Show retrieved context, an ungrounded answer, the grounded prompt, and span checks."""

import argparse

from grounded.citations import (
    check_answer,
    grounded_answer,
    prompt_lines,
    retrieved_context,
    ungrounded_answer,
)
from grounded.rewrite import ORIGINAL

CASES = {
    "ungrounded": None,
    "chunk-only": {
        "answer": "Temporary workers receive loaner laptops only after signing equipment forms.",
        "citation": "[laptop-loaner]",
        "span": "Temporary workers receive loaner laptops only after signing equipment forms.",
    },
    "wrong-chunk": {
        "answer": "Temporary workers receive loaner laptops only after signing equipment forms.",
        "citation": "[laptop-request-log:0-69]",
        "span": "Contractor requests for a spare computer are logged by the help desk.",
    },
    "bad-offsets": {
        "answer": "Temporary workers receive loaner laptops only after signing equipment forms.",
        "citation": "[laptop-loaner:0-20]",
        "span": "Temporary workers receive loaner laptops only after signing equipment forms.",
    },
}


def print_context(context: list[dict]) -> None:
    print(f"question: {ORIGINAL}")
    print("retrieved context after Lesson 17 multi-query fusion:")
    for row in context:
        print(
            f"CONTEXT {row['rank']} {row['chunk_id']}"
            f" | chars={row['chars']}"
            f" | rrf={row['rrf']:.4f}"
            f" | {row['text']}"
        )
        print(f"  offsets: 0-{row['chars']} covers this chunk text")


def print_answer(record: dict, label: str) -> None:
    print(f"{label} ANSWER: {record['answer']}")
    print(f"{label} CITATION: {record['citation']}")
    print(f"{label} SPAN: {record['span']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--view",
        choices=["context", "ungrounded", "prompt", "grounded", "validate", "reject"],
        required=True,
    )
    parser.add_argument("--role", choices=["employee", "contractor", "admin"], default="contractor")
    parser.add_argument(
        "--case",
        choices=["chunk-only", "wrong-chunk", "bad-offsets"],
        default="bad-offsets",
    )
    args = parser.parse_args()
    context = retrieved_context(args.role)

    if args.view == "context":
        print_context(context)
        ids = [row["chunk_id"] for row in context]
        if ids and ids[0] == "laptop-loaner":
            print("CONTEXT RESULT: laptop-loaner is the first retrieved chunk")
        return

    if args.view == "ungrounded":
        print_context(context)
        print("naive answer, written without a citation:")
        print_answer(ungrounded_answer(), "UNGROUNDED")
        print("UNGROUNDED RESULT: the answer has no chunk id and no span")
        return

    if args.view == "prompt":
        print("grounded prompt:")
        for line in prompt_lines():
            print(line)
        return

    if args.view == "grounded":
        print(f"question: {ORIGINAL}")
        record = grounded_answer(context)
        print_answer(record, "GROUNDED")
        print(
            f"GROUNDED RESULT: {record['citation']} quotes "
            f"{record['chunk_id']} characters {record['start']} to {record['end']}"
        )
        return

    if args.view == "validate":
        record = grounded_answer(context)
        print_answer(record, "GROUNDED")
        report = check_answer(record["answer"], record["citation"], record["span"], context)
        for line in report["checks"]:
            print(line)
        print(f"VALIDATE RESULT: {report['status']}, {report['reason']}")
        return

    case = CASES[args.case]
    print(f"case: {args.case}")
    print_answer(case, "CANDIDATE")
    report = check_answer(case["answer"], case["citation"], case["span"], context)
    for line in report["checks"]:
        print(line)
    print(f"REJECT RESULT: {report['status']}, {report['reason']}")


if __name__ == "__main__":
    main()
