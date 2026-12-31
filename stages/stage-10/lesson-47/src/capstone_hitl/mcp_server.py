"""Allowlisted JSON-RPC 2.0 MCP server for Hybrid RAG search, order lookup, and tickets."""
from typing import Any
from capstone_hitl.kb import KB_DOCS, ORDERS
from capstone_hitl.security import assert_tool_allowed


class SecureMCPServer:
    def __init__(self) -> None:
        self.tickets: list[dict[str, Any]] = []

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        assert_tool_allowed(name)
        if name == "search_kb":
            q = str(arguments.get("query", "")).lower()
            hits = []
            for d in KB_DOCS:
                score = sum(1 for w in q.split() if len(w) > 3 and w in f"{d.title} {d.text}".lower())
                if "broken" in q and d.doc_id == "POL-204":
                    score += 3
                if "money" in q and d.doc_id == "POL-101":
                    score += 3
                hits.append((score, d))
            hits.sort(key=lambda x: (-x[0], x[1].doc_id))
            top = [{"doc_id": d.doc_id, "title": d.title, "snippet": d.text} for _, d in hits[:2]]
            return {"hits": top}
        if name == "lookup_order":
            oid = str(arguments.get("order_id", "")).upper()
            return {"found": oid in ORDERS, "order": ORDERS.get(oid)}
        if name == "create_ticket":
            tid = f"TKT-{2001 + len(self.tickets)}"
            ticket = {
                "ticket_id": tid,
                "order_id": str(arguments.get("order_id", "NONE")).upper(),
                "reason": str(arguments.get("reason", "escalation")),
                "priority": str(arguments.get("priority", "high")),
                "status": "open",
            }
            self.tickets.append(ticket)
            return {"ticket": ticket}
        raise PermissionError(f"Tool not allowlisted: {name}")
