"""Help-desk agent orchestrating Hybrid RAG and MCP tool calls."""
from dataclasses import dataclass
import re
from capstone_helpdesk.mcp_server import MCPServer

ESCALATION_TERMS = ("damaged", "broken", "cracked", "missing", "duplicate", "double charged")


@dataclass
class AgentAnswer:
    answer: str
    citations: list[str]
    tool_calls: list[str]
    ticket_id: str | None


class HelpDeskAgent:
    def __init__(self, mcp: MCPServer) -> None:
        self.mcp = mcp

    def _call_tool(self, name: str, arguments: dict) -> dict:
        resp = self.mcp.handle_rpc({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        })
        return resp["result"]

    def handle(self, question: str) -> AgentAnswer:
        tool_calls: list[str] = []
        order_info = None
        match = re.search(r"ORD-\d+", question.upper())
        if match:
            order_id = match.group(0)
            tool_calls.append(f"lookup_order({order_id})")
            res = self._call_tool("lookup_order", {"order_id": order_id})
            order_info = res["order"]

        tool_calls.append("search_kb")
        kb_res = self._call_tool("search_kb", {"query": question, "top_k": 2})
        hits = kb_res["hits"]
        citations = [h["doc_id"] for h in hits]

        ticket_id = None
        q_low = question.lower()
        if any(term in q_low for term in ESCALATION_TERMS):
            oid = order_info["order_id"] if order_info else "NONE"
            tool_calls.append(f"create_ticket({oid}, priority=high)")
            t_res = self._call_tool("create_ticket", {"order_id": oid, "reason": question, "priority": "high"})
            ticket_id = t_res["ticket"]["ticket_id"]

        parts = [f"Policy [{hits[0]['doc_id']}]: {hits[0]['snippet']}"]
        if order_info:
            parts.insert(0, f"Order {order_info['order_id']} ({order_info['item']}, status={order_info['status']}).")
        if ticket_id:
            parts.append(f"Opened high-priority ticket {ticket_id}.")
        return AgentAnswer(" ".join(parts), citations, tool_calls, ticket_id)
