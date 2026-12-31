"""Print the naive log, the sanitized log, or the traced spans."""

from __future__ import annotations

import argparse
import json

from trace_lab.tracing import load_request, naive_log, run_traced_agent, sanitized_log


def show_request() -> None:
    request = load_request()
    print("REQUEST FILE: data/request.json")
    print(f"CONVERSATION: {request['conversation_id']}")
    print(f"ORDER: {request['order_id']}")
    print(f"USER MESSAGE: {request['user_message']}")


def show_logs() -> None:
    request = load_request()
    print("NAIVE LOG:", naive_log(request))
    print("SANITIZED LOG:", sanitized_log(request))


def show_trace(sanitize: bool) -> None:
    result = run_traced_agent(sanitize=sanitize)
    label = "SANITIZED TRACE" if sanitize else "RAW TRACE"
    print(f"{label} SPANS: {len(result['spans'])}")
    for span in result["spans"]:
        parent = span["parent_span_id"] or "none"
        print(f"SPAN {span['name']}")
        print(f"  KIND: {span['kind']}")
        print(f"  PARENT: {parent}")
        for key in sorted(span["attributes"]):
            print(f"  {key}: {span['attributes'][key]}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True, choices=["request", "logs", "raw-trace", "sanitized-trace"])
    args = parser.parse_args()
    if args.case == "request":
        show_request()
    elif args.case == "logs":
        show_logs()
    elif args.case == "raw-trace":
        show_trace(sanitize=False)
    else:
        show_trace(sanitize=True)


if __name__ == "__main__":
    main()
