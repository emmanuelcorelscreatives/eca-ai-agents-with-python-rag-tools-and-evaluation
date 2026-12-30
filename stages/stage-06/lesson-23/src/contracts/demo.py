"""Show naive tool calls, then contract-checked calls."""

import argparse

from contracts.contracts import naive_call, reset_state, safe_call

CASES = [
    "naive_retry",
    "safe_retry",
    "missing_key",
    "wrong_type",
    "extra_argument",
    "read_only",
    "key_conflict",
    "new_key",
]


def show(label: str, step: int, name: str, result: dict) -> None:
    print(f"step {step}: {label} {name}")
    print(f"  decision: {result['decision']}")
    print(f"  observation: {result['observation']}")
    print(f"  tickets stored: {result['tickets']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    reset_state()
    print(f"case: {args.case}")

    if args.case == "naive_retry":
        first = naive_call("create_ticket", {"summary": "Printer is offline"})
        second = naive_call("create_ticket", {"summary": "Printer is offline"})
        show("naive", 1, "create_ticket", first)
        show("naive", 2, "create_ticket", second)
        print("NAIVE RESULT: retry created a second ticket")
        return

    if args.case == "safe_retry":
        call = {"summary": "Printer is offline", "idempotency_key": "retry-1"}
        first = safe_call("create_ticket", call)
        second = safe_call("create_ticket", dict(call))
        show("safe", 1, "create_ticket", first)
        show("safe", 2, "create_ticket", second)
        print("SAFE RESULT: retry replayed the first ticket")
        return

    if args.case == "missing_key":
        result = safe_call("create_ticket", {"summary": "Printer is offline"})
        show("safe", 1, "create_ticket", result)
        print("SAFE RESULT: write rejected before execution")
        return

    if args.case == "wrong_type":
        result = safe_call("create_ticket", {"summary": 7, "idempotency_key": "retry-2"})
        show("safe", 1, "create_ticket", result)
        print("SAFE RESULT: write rejected before execution")
        return

    if args.case == "extra_argument":
        result = safe_call(
            "create_ticket",
            {"summary": "Printer is offline", "idempotency_key": "retry-3", "priority": "high"},
        )
        show("safe", 1, "create_ticket", result)
        print("SAFE RESULT: write rejected before execution")
        return

    if args.case == "read_only":
        result = safe_call("lookup_policy", {"topic": "guest_wifi"})
        show("safe", 1, "lookup_policy", result)
        print("SAFE RESULT: read-only lookup did not create a ticket")
        return

    if args.case == "key_conflict":
        first = safe_call("create_ticket", {"summary": "Printer is offline", "idempotency_key": "retry-1"})
        second = safe_call("create_ticket", {"summary": "Laptop will not boot", "idempotency_key": "retry-1"})
        show("safe", 1, "create_ticket", first)
        show("safe", 2, "create_ticket", second)
        print("SAFE RESULT: reused key with a different summary was rejected")
        return

    first = safe_call("create_ticket", {"summary": "Printer is offline", "idempotency_key": "retry-1"})
    second = safe_call("create_ticket", {"summary": "Laptop will not boot", "idempotency_key": "retry-4"})
    show("safe", 1, "create_ticket", first)
    show("safe", 2, "create_ticket", second)
    print("SAFE RESULT: a new idempotency key created a second ticket")


if __name__ == "__main__":
    main()
