"""Show the naive harness, then the bounded harness."""

import argparse
import json

from harness.loop import naive_harness, run_harness
from harness.model import SCRIPTS


def show_steps(steps: list[dict]) -> None:
    for item in steps:
        args = json.dumps(item["arguments"], sort_keys=True)
        print(f"step {item['step']}: {item['decision']} {item['name']} {args}")
        print(f"  observation: {item['observation']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["naive", "harness"], required=True)
    parser.add_argument("--case", choices=list(SCRIPTS), default="guest_wifi")
    args = parser.parse_args()
    record = naive_harness(args.case) if args.view == "naive" else run_harness(args.case)
    label = "NAIVE" if args.view == "naive" else "HARNESS"
    print(f"case: {args.case}")
    print(f"view: {args.view}")
    show_steps(record["steps"])
    if record["answer"]:
        print(f"{label} ANSWER: {record['answer']}")
    print(f"{label} RESULT: {record['status']}, {record['reason']}")


if __name__ == "__main__":
    main()
