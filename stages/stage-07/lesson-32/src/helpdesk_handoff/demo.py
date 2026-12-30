"""Offline Lesson 32 demos. Routing is deterministic. No provider is called."""

import argparse
from importlib.metadata import version

from helpdesk_handoff.compare import format_matrix
from helpdesk_handoff.graph import build_graph, start_state
from helpdesk_handoff.naive import answer_everything


def show(prefix: str, out: dict) -> None:
    print(f"{prefix} TOPIC:", out["topic"])
    print(f"{prefix} SPECIALIST:", out["specialist"])
    print(f"{prefix} ANSWER:", out["answer"])
    handoff = out.get("handoff")
    if handoff:
        print(f"{prefix} HANDOFF FROM:", handoff["from"])
        print(f"{prefix} HANDOFF TO:", handoff["to"])
        print(f"{prefix} HANDOFF TICKET:", handoff["ticket_id"])
        print(f"{prefix} HANDOFF REASON:", handoff["reason"])
    else:
        print(f"{prefix} HANDOFF:", handoff)
    print(f"{prefix} TRACE:", out["trace"])


def case_version() -> None:
    print("langgraph", version("langgraph"))


def case_naive() -> None:
    out = answer_everything("refund")
    show("NAIVE", out)
    print("NAIVE RESULT: one general agent answered and never handed off")


def run_topic(topic: str, ticket_id: str, prefix: str, result: str) -> None:
    graph = build_graph()
    out = graph.invoke(start_state(topic, ticket_id))
    show(prefix, out)
    print(f"{prefix} RESULT:", result)


def case_billing() -> None:
    run_topic("refund", "T-100", "BILLING", "triage handed the refund ticket to billing")


def case_it() -> None:
    run_topic("printer", "T-200", "IT", "triage handed the printer ticket to it")


def case_escalation() -> None:
    run_topic("unknown", "T-300", "ESCALATION", "triage handed the unknown ticket to escalation")


def case_compare() -> None:
    for line in format_matrix():
        print(line)
    print("COMPARE RESULT: four frameworks, choose by the workflow you must control")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--case",
        choices=["version", "naive", "billing", "it", "escalation", "compare"],
        required=True,
    )
    args = parser.parse_args()
    {
        "version": case_version,
        "naive": case_naive,
        "billing": case_billing,
        "it": case_it,
        "escalation": case_escalation,
        "compare": case_compare,
    }[args.case]()


if __name__ == "__main__":
    main()
