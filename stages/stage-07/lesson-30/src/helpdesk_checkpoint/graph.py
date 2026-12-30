"""Help-desk state graph that can checkpoint to SQLite and resume after a crash."""

import os
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from helpdesk_checkpoint.knowledge import lookup_article


class HelpDeskState(TypedDict):
    topic: str
    article: str
    route: str
    answer: str
    path: list[str]


def lookup(state: HelpDeskState) -> dict:
    article = lookup_article(state["topic"])
    return {"article": article, "path": list(state.get("path", [])) + ["lookup"]}


def route_after_lookup(state: HelpDeskState) -> str:
    if state["article"] == "not found":
        return "missing"
    return "answer"


def crash_if_requested() -> None:
    if os.environ.get("HELPDESK_CRASH") == "1":
        raise RuntimeError("simulated crash after lookup")


def answer(state: HelpDeskState) -> dict:
    crash_if_requested()
    return {
        "route": "answer",
        "answer": f"answered: {state['article']}",
        "path": list(state["path"]) + ["answer"],
    }


def missing(state: HelpDeskState) -> dict:
    crash_if_requested()
    return {
        "route": "missing",
        "answer": f"no article for {state['topic']}",
        "path": list(state["path"]) + ["missing"],
    }


def build_graph(checkpointer=None):
    builder = StateGraph(HelpDeskState)
    builder.add_node("lookup", lookup)
    builder.add_node("answer", answer)
    builder.add_node("missing", missing)
    builder.add_edge(START, "lookup")
    builder.add_conditional_edges(
        "lookup",
        route_after_lookup,
        {"answer": "answer", "missing": "missing"},
    )
    builder.add_edge("answer", END)
    builder.add_edge("missing", END)
    return builder.compile(checkpointer=checkpointer)


START_STATE = {"topic": "printer", "article": "", "route": "", "answer": "", "path": []}
THREAD = {"configurable": {"thread_id": "ticket-printer"}}
