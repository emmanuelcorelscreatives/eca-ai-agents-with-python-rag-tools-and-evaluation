"""Deterministic CLI demos for Hybrid RAG, MCP JSON-RPC, and the Capstone Help-Desk Agent."""
import argparse
from fastapi.testclient import TestClient
from capstone_helpdesk.app import create_app
from capstone_helpdesk.hybrid_rag import bm25_scores, hybrid_search, vector_scores


def run_case(case: str) -> None:
    client = TestClient(create_app())
    if case == "rag":
        q = "broken laptop money back"
        print(f"QUERY: {q}")
        print(f"BM25:   {bm25_scores(q)}")
        print(f"VECTOR: {vector_scores(q)}")
        for i, h in enumerate(hybrid_search(q, top_k=2), 1):
            print(f"RRF #{i}: {h.doc_id} ({h.title}) score={h.rrf_score} bm25_rank={h.bm25_rank} vec_rank={h.vec_rank}")
    elif case == "mcp":
        r1 = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).json()
        names = [t["name"] for t in r1["result"]["tools"]]
        print(f"MCP TOOLS ({len(names)}): {names}")
        r2 = client.post("/mcp", json={
            "jsonrpc": "2.0", "id": 2, "method": "tools/call",
            "params": {"name": "lookup_order", "arguments": {"order_id": "ORD-8821"}},
        }).json()
        print(f"LOOKUP ORD-8821: {r2['result']['order']}")
    elif case == "agent":
        q = "My broken laptop from ORD-8821 arrived cracked, can I get a replacement?"
        r = client.post("/helpdesk/ask", json={"question": q})
        d = r.json()
        print(f"STATUS: {r.status_code}")
        print(f"TOOL CALLS: {d['tool_calls']}")
        print(f"CITATIONS:  {d['citations']}")
        print(f"TICKET ID:  {d['ticket_id']}")
        print(f"ANSWER:     {d['answer']}")
    elif case == "policy":
        q = "What is your refund window?"
        r = client.post("/helpdesk/ask", json={"question": q})
        d = r.json()
        print(f"STATUS: {r.status_code}")
        print(f"TOOL CALLS: {d['tool_calls']}")
        print(f"CITATIONS:  {d['citations']}")
        print(f"TICKET ID:  {d['ticket_id']}")
        print(f"ANSWER:     {d['answer']}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--case", choices=["rag", "mcp", "agent", "policy"], required=True)
    run_case(p.parse_args().case)
