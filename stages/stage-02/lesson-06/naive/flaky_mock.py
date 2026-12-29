"""Failure-first example: a mock that is not deterministic.

Each call mixes in the clock, so two identical prompts can return different
text. A pytest suite built on this mock passes on one run and fails on the next.
"""

from __future__ import annotations

import argparse
import time


def flaky_answer(prompt: str) -> str:
    # The clock changes between calls, so the "mock" is not repeatable.
    stamp = int(time.time() * 1000) % 100000
    return f"answer for {prompt!r} generated at tick {stamp}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", default="How do I reset the VPN?")
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    answers = []
    for i in range(1, args.runs + 1):
        text = flaky_answer(args.prompt)
        answers.append(text)
        print(f"run {i}: {text}")
        time.sleep(0.05)
    unique = len(set(answers))
    print(f"unique answers: {unique} of {args.runs}")
    if unique > 1:
        print("RESULT NOT DETERMINISTIC: the same prompt produced different answers")
    else:
        print("RESULT happened to match this time")


if __name__ == "__main__":
    main()
