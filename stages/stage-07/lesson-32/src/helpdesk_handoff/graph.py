"""Triage router that hands a ticket to one specialist with an explicit envelope."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


class HandoffState(TypedDict):
    ticket_id: str
    topic: str
    specialist: str
    answer: str
    handoff: dict
    trace: list[str]


BILLING = {"invoice", "refund", "billing"}
IT = {"printer", "vpn", "password"}


def classify(topic: str) -> str:
    if topic in BILLING:
        return "billing"
    if topic in IT:
        return "it"
    return "escalation"


def triage(state: HandoffState) -> Command:
    specialist = classify(state["topic"])
    envelope = {
        "from": "triage",
        "to": specialist,
        "ticket_id": state["ticket_id"],
        "topic": state["topic"],
        "reason": f"topic {state['topic']} belongs to {specialist}",
    }
    return Command(
        goto=specialist,
        update={
            "specialist": specialist,
            "handoff": envelope,
            "trace": list(state.get("trace", [])) + ["triage", f"handoff:{specialist}"],
        },
    )


def billing(state: HandoffState) -> dict:
    return {
        "answer": f"billing specialist handled {state['topic']} for {state['ticket_id']}",
        "trace": list(state["trace"]) + ["billing"],
    }


def it_support(state: HandoffState) -> dict:
    return {
        "answer": f"it specialist handled {state['topic']} for {state['ticket_id']}",
        "trace": list(state["trace"]) + ["it"],
    }


def escalation(state: HandoffState) -> dict:
    return {
        "answer": f"escalation specialist handled {state['topic']} for {state['ticket_id']}",
        "trace": list(state["trace"]) + ["escalation"],
    }


def build_graph():
    builder = StateGraph(HandoffState)
    builder.add_node("triage", triage)
    builder.add_node("billing", billing)
    builder.add_node("it", it_support)
    builder.add_node("escalation", escalation)
    builder.add_edge(START, "triage")
    builder.add_edge("billing", END)
    builder.add_edge("it", END)
    builder.add_edge("escalation", END)
    return builder.compile()


def start_state(topic: str, ticket_id: str) -> dict:
    return {
        "ticket_id": ticket_id,
        "topic": topic,
        "specialist": "",
        "answer": "",
        "handoff": {},
        "trace": [],
    }
