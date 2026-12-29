"""Failure-first handler: accept any JSON object, and retry every other reply the same way."""

import argparse
import json

from helpdesk_retries.scripted import load_case


def naive_handle(replies: list[dict], max_attempts: int = 3) -> None:
    for attempt, reply in enumerate(replies[:max_attempts], start=1):
        content = reply.get("content", "")
        reason = reply.get("finish_reason", "stop")
        print(f"attempt {attempt}: finish_reason={reason}")
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            print("  NAIVE: not JSON, retry the same way")
            continue
        if isinstance(parsed, dict) and ("text" in parsed or "answer" in parsed):
            print("  NAIVE ACCEPTED: JSON parsed and has text")
            print(f"  text: {parsed.get('text') or parsed.get('answer')}")
            return
        print("  NAIVE: JSON object missing text, retry the same way")
    print("NAIVE STOPPED: attempts used, no distinction between refusal, truncation, and bad JSON")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    args = parser.parse_args()
    print(f"case: samples/{args.case}")
    naive_handle(load_case(args.case))


if __name__ == "__main__":
    main()
