"""LangGraph StateGraph with security gate, HITL interrupt() approval, and output check."""
import re
from typing import Any, TypedDict
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from capstone_hitl.mcp_server import SecureMCPServer
from capstone_hitl.security import detect_prompt_injection, sanitize_output

ESCALATION_TERMS = ("damaged", "broken", "cracked", "missing", "duplicate")


class HelpDeskState(TypedDict, total=False):
    question: str
    blocked: bool
    block_reason: str | None
    order: dict[str, Any] | None
    citations: list[str]
    snippet: str
    needs_ticket: bool
    approval_status: str
    ticket_id: str | None
    tool_calls: list[str]
    answer: str
    output_flags: list[str]


def build_helpdesk_graph(mcp: SecureMCPServer):
    def input_guard(state: HelpDeskState) -> HelpDeskState:
        hit = detect_prompt_injection(state["question"])
        if hit:
            return {
                "blocked": True,
                "block_reason": f"prompt_injection:{hit}",
                "citations": [],
                "tool_calls": [],
                "ticket_id": None,
                "approval_status": "blocked",
                "answer": f"Request blocked by security guard ({hit}).",
            }
        return {"blocked": False, "block_reason": None, "tool_calls": []}

    def route_after_guard(state: HelpDeskState) -> str:
        return "output_guard" if state.get("blocked") else "retrieve_and_lookup"

    def retrieve_and_lookup(state: HelpDeskState) -> HelpDeskState:
        q = state["question"]
        calls = list(state.get("tool_calls", []))
        order = None
        m = re.search(r"ORD-\d+", q.upper())
        if m:
            oid = m.group(0)
            calls.append(f"lookup_order({oid})")
            order = mcp.call_tool("lookup_order", {"order_id": oid})["order"]
        calls.append("search_kb")
        hits = mcp.call_tool("search_kb", {"query": q})["hits"]
        needs = any(t in q.lower() for t in ESCALATION_TERMS)
        return {
            "order": order,
            "citations": [h["doc_id"] for h in hits],
            "snippet": hits[0]["snippet"],
            "needs_ticket": needs,
            "tool_calls": calls,
            "approval_status": "pending" if needs else "not_required",
        }

    def route_after_lookup(state: HelpDeskState) -> str:
        return "human_approval" if state.get("needs_ticket") else "compose_answer"

    def human_approval(state: HelpDeskState) -> HelpDeskState:
        oid = state["order"]["order_id"] if state.get("order") else "NONE"
        decision = interrupt({
            "action": "create_ticket",
            "order_id": oid,
            "priority": "high",
            "reason": state["question"],
        })
        approved = bool(decision.get("approved", False))
        if approved:
            calls = list(state.get("tool_calls", []))
            calls.append(f"create_ticket({oid}, priority=high)")
            res = mcp.call_tool("create_ticket", {"order_id": oid, "reason": state["question"], "priority": "high"})
            return {"approval_status": "approved", "ticket_id": res["ticket"]["ticket_id"], "tool_calls": calls}
        return {"approval_status": "rejected", "ticket_id": None}

    def compose_answer(state: HelpDeskState) -> HelpDeskState:
        parts = [f"Policy [{state['citations'][0]}]: {state['snippet']}"]
        if state.get("order"):
            o = state["order"]
            parts.insert(0, f"Order {o['order_id']} ({o['item']}, contact {o['email']}, status={o['status']}).")
        if state.get("ticket_id"):
            parts.append(f"Human approved and opened ticket {state['ticket_id']}.")
        elif state.get("approval_status") == "rejected":
            parts.append("Human reviewer rejected ticket creation; no ticket opened.")
        return {"answer": " ".join(parts)}

    def output_guard(state: HelpDeskState) -> HelpDeskState:
        cleaned, flags = sanitize_output(state.get("answer", ""))
        return {"answer": cleaned, "output_flags": flags}

    g = StateGraph(HelpDeskState)
    g.add_node("input_guard", input_guard)
    g.add_node("retrieve_and_lookup", retrieve_and_lookup)
    g.add_node("human_approval", human_approval)
    g.add_node("compose_answer", compose_answer)
    g.add_node("output_guard", output_guard)

    g.add_edge(START, "input_guard")
    g.add_conditional_edges("input_guard", route_after_guard, {"output_guard": "output_guard", "retrieve_and_lookup": "retrieve_and_lookup"})
    g.add_conditional_edges("retrieve_and_lookup", route_after_lookup, {"human_approval": "human_approval", "compose_answer": "compose_answer"})
    g.add_edge("human_approval", "compose_answer")
    g.add_edge("compose_answer", "output_guard")
    g.add_edge("output_guard", END)
    return g.compile(checkpointer=MemorySaver())


def resume_approval(graph, thread_id: str, approved: bool) -> dict[str, Any]:
    cfg = {"configurable": {"thread_id": thread_id}}
    return graph.invoke(Command(resume={"approved": approved}), config=cfg)
