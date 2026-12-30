"""Show the naive top-chunk answer, the pipeline trace, then the engine decision."""

import argparse

from grounded.engine import CASES, naive_engine, run_engine


def print_rows(rows: list[dict]) -> None:
    for row in rows:
        print(
            f"rank {row['rank']}: {row['chunk_id']} updated={row['updated']} "
            f"source={row['source']} pair={row['pair_score']:.1f}"
        )
        print(f"  text: {row['text']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["naive", "pipeline", "engine"], required=True)
    parser.add_argument("--case", choices=list(CASES), default="loaner")
    parser.add_argument("--role", choices=["employee", "contractor", "admin"], default="contractor")
    args = parser.parse_args()
    query = CASES[args.case]

    if args.view == "naive":
        record = naive_engine(query, args.role)
        print(f"question: {query}")
        print(f"role: {args.role}")
        print(f"eligible: {record['eligible']} of {record['corpus']}")
        print_rows(record["rows"])
        print(f"NAIVE ANSWER: {record['answer']}")
        print(f"NAIVE CITATION: {record['citation']}")
        print("NAIVE RESULT: copied the top reranked chunk")
        return

    report = run_engine(query, args.role)
    print(f"question: {report['question']}")
    print(f"role: {report['role']}")
    print(f"case: {args.case}")
    if report["applied"]:
        print("rewrite: " + "; ".join(report["applied"]))
        print(f"search query: {report['search_query']}")
    else:
        print("rewrite: none")
        print(f"search query: {report['search_query']}")
    print(f"access: {report['eligible']} of {report['corpus']} chunks eligible")
    print("retrieved: " + ", ".join(report["retrieved"]))

    if args.view == "pipeline":
        print_rows(report["rows"])
        return

    for item in report.get("conflicts", []):
        print(f"CONFLICT {item['chunk_id']} updated={item['updated']} citation={item['citation']}")
        print(f"  text: {item['text']}")
    print(f"ENGINE ANSWER: {report['answer']}")
    print(f"ENGINE CITATION: {report['citation']}")
    if "verification" in report:
        print(f"VERIFY: {report['verification']['status']}, {report['verification']['reason']}")
    print(f"ENGINE RESULT: {report['status']}, {report['reason']}")


if __name__ == "__main__":
    main()
