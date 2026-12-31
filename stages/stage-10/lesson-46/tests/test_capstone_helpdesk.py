"""Pytest suite locking Hybrid RAG, MCP JSON-RPC, and Help-Desk Agent behavior."""
from fastapi.testclient import TestClient
from capstone_helpdesk.app import create_app
from capstone_helpdesk.hybrid_rag import hybrid_search


def test_hybrid_rag_catches_synonyms_and_codes() -> None:
    hits = hybrid_search("broken laptop money back", top_k=2)
    ids = [h.doc_id for h in hits]
    assert "POL-204" in ids and "POL-101" in ids


def test_mcp_tools_list_exposes_three_tools() -> None:
    client = TestClient(create_app())
    r = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert r.status_code == 200
    names = [t["name"] for t in r.json()["result"]["tools"]]
    assert names == ["search_kb", "lookup_order", "create_ticket"]


def test_mcp_lookup_order_and_unknown_tool_error() -> None:
    client = TestClient(create_app())
    ok = client.post("/mcp", json={
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "lookup_order", "arguments": {"order_id": "ORD-8821"}},
    }).json()
    assert ok["result"]["found"] is True
    assert ok["result"]["order"]["item"] == "ProBook 14 Laptop"
    bad = client.post("/mcp", json={
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "delete_db", "arguments": {}},
    }).json()
    assert bad["error"]["code"] == -32602


def test_agent_damaged_order_calls_all_three_tools_and_opens_ticket() -> None:
    client = TestClient(create_app())
    r = client.post("/helpdesk/ask", json={
        "question": "My broken laptop from ORD-8821 arrived cracked, can I get a replacement?"
    })
    assert r.status_code == 200
    d = r.json()
    assert d["ticket_id"] == "TKT-1001"
    assert "POL-204" in d["citations"]
    assert len(d["tool_calls"]) == 3


def test_agent_simple_policy_question_skips_ticket() -> None:
    client = TestClient(create_app())
    r = client.post("/helpdesk/ask", json={"question": "What is your refund window?"})
    assert r.status_code == 200
    d = r.json()
    assert d["ticket_id"] is None
    assert d["citations"][0] == "POL-101"
    assert d["tool_calls"] == ["search_kb"]


def test_fastapi_health_endpoint() -> None:
    client = TestClient(create_app())
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
