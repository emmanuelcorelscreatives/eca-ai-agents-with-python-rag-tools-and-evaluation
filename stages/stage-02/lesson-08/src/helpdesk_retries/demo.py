"""Run the naive handler or the classified retry loop on a scripted case."""

import argparse

from helpdesk_retries.loop import run_loop
from helpdesk_retries.scripted import load_case


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    args = parser.parse_args()
    print(f"case: samples/{args.case}")
    outcome = run_loop(load_case(args.case))
    for line in outcome.log:
        print(line)
    print(f"RESULT: {outcome.status} after {outcome.attempts} attempt(s)")


if __name__ == "__main__":
    main()
