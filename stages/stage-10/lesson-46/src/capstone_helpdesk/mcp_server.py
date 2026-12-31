"""JSON-RPC 2.0 MCP server exposing search_kb, lookup_order, and create_ticket."""
from dataclasses import asdict
from typing import Any
from capstone_helpdesk.hybrid_rag import hybrid_search
from capstone_helpdesk.kb import ORDERS


TOOL_SPECS: list[dict[str, Any]] = [
    {
        "name": "search_kb",
        "description": "Run Hybrid RAG (BM25 + vector RRF) over company help-desk policies.",
        "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "top_k": {"type": "integer"}}},
    },
    {
        "name": "lookup_order",
        "description": "Look up order status, item, and amount by order ID.",
        "inputSchema": {"type": "object", "properties": {"order_id": {"type": "string"}}},
    },
    {
        "name": "create_ticket",
        "description": "Open a support ticket for damaged items, missing packages, or billing disputes.",
        "inputSchema": {"type": "object", "properties": {"order_id": {"type": "string"}, "reason": {"type": "string"}, "priority": {"type": "string"}}},
    },
]


class MCPServer:
    def __init__(self) -> None:
        self.tickets: list[dict[str, Any]] = []

    def handle_rpc(self, payload: dict[str, Any]) -> dict[str, Any]:
        req_id = payload.get("id", 1)
        method = payload.get("method")
        params = payload.get("params") or {}
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOL_SPECS}}
        if method != "tools/call":
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "search_kb":
            hits = [asdict(h) for h in hybrid_search(args.get("query", ""), top_k=int(args.get("top_k", 2)))]
            return {"jsonrpc": "2.0", "id": req_id, "result": {"hits": hits}}
        if name == "lookup_order":
            oid = str(args.get("order_id", "")).upper()
            order = ORDERS.get(oid)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"found": order is not None, "order": order}}
        if name == "create_ticket":
            ticket_id = f"TKT-{1001 + len(self.tickets)}"
            ticket = {
                "ticket_id": ticket_id,
                "order_id": str(args.get("order_id", "NONE")).upper(),
                "reason": str(args.get("reason", "customer issue")),
                "priority": str(args.get("priority", "normal")),
                "status": "open",
            }
            self.tickets.append(ticket)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"ticket": ticket}}
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown tool: {name}"}}
