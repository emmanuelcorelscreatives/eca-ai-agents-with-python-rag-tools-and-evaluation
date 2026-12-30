"""Show a conflicting naive answer, the retrieved policies, then the decision."""

import argparse

from grounded.decide import (
    CASES,
    citation_for,
    decide,
    naive_conflict_answer,
    retrieved_rows,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["naive", "evidence", "decide"], required=True)
    parser.add_argument("--case", choices=list(CASES), default="conflict")
    parser.add_argument("--role", choices=["employee", "contractor", "admin"], default="employee")
    args = parser.parse_args()
    query = CASES[args.case]

    if args.view == "naive":
        record = naive_conflict_answer(args.role)
        print(f"question: {query}")
        print(f"role: {args.role}")
        print(f"NAIVE ANSWER: {record['answer']}")
        print(f"NAIVE CITATION: {record['citation']}")
        print(f"NAIVE SPAN: {record['span']}")
        print("NAIVE RESULT: answered from the stale shared-password policy")
        return

    if args.view == "evidence":
        print(f"question: {query}")
        print(f"role: {args.role}")
        print(f"case: {args.case}")
        for row in retrieved_rows(query, args.role):
            print(
                f"rank {row['rank']}: {row['chunk_id']} updated={row['updated']} "
                f"source={row['source']} boosted={row['boosted']:.4f}"
            )
            print(f"  text: {row['text']}")
            print(f"  citation: {citation_for(row['chunk_id'])}")
        return

    report = decide(query, args.role)
    print(f"question: {report['question']}")
    print(f"role: {report['role']}")
    print(f"case: {args.case}")
    print("retrieved: " + ", ".join(report["retrieved"]))
    for item in report.get("conflicts", []):
        print(f"CONFLICT {item['chunk_id']} updated={item['updated']} citation={item['citation']}")
        print(f"  text: {item['text']}")
    print(f"DECISION ANSWER: {report['answer']}")
    print(f"DECISION CITATION: {report['citation']}")
    print(f"DECISION RESULT: {report['status']}, {report['reason']}")


if __name__ == "__main__":
    main()
