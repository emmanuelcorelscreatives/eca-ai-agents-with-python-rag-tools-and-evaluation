"""Approval queue that pauses with interrupt() before a ticket is submitted."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from helpdesk_approval.knowledge import lookup_article


class ApprovalState(TypedDict):
    topic: str
    draft: str
    decision: str
    status: str
    submitted: bool
    path: list[str]


def draft_ticket(state: ApprovalState) -> dict:
    article = lookup_article(state["topic"])
    draft = f"Ticket for {state['topic']}: {article}"
    return {
        "draft": draft,
        "status": "drafted",
        "submitted": False,
        "path": list(state.get("path", [])) + ["draft"],
    }


def review_ticket(state: ApprovalState) -> dict:
    decision = interrupt(
        {
            "question": "Approve this support ticket?",
            "draft": state["draft"],
            "status": state["status"],
        }
    )
    return {
        "decision": str(decision),
        "path": list(state["path"]) + ["review"],
    }


def route_after_review(state: ApprovalState) -> str:
    if state["decision"] == "approve":
        return "execute"
    return "reject"


def execute_ticket(state: ApprovalState) -> dict:
    return {
        "status": "submitted",
        "submitted": True,
        "path": list(state["path"]) + ["execute"],
    }


def reject_ticket(state: ApprovalState) -> dict:
    return {
        "status": "rejected",
        "submitted": False,
        "path": list(state["path"]) + ["reject"],
    }


def build_graph(checkpointer=None):
    builder = StateGraph(ApprovalState)
    builder.add_node("draft", draft_ticket)
    builder.add_node("review", review_ticket)
    builder.add_node("execute", execute_ticket)
    builder.add_node("reject", reject_ticket)
    builder.add_edge(START, "draft")
    builder.add_edge("draft", "review")
    builder.add_conditional_edges(
        "review",
        route_after_review,
        {"execute": "execute", "reject": "reject"},
    )
    builder.add_edge("execute", END)
    builder.add_edge("reject", END)
    return builder.compile(checkpointer=checkpointer)


START_STATE = {
    "topic": "printer",
    "draft": "",
    "decision": "",
    "status": "",
    "submitted": False,
    "path": [],
}


def thread(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}
