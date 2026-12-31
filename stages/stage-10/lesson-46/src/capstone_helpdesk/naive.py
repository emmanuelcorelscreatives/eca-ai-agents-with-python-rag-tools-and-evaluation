"""Naive baseline: plain keyword substring lookup with no Hybrid RAG and no MCP tools."""
from capstone_helpdesk.kb import KB_DOCS


def naive_answer(question: str) -> None:
    q = question.lower()
    matches = [d.doc_id for d in KB_DOCS if any(w in d.text.lower() for w in q.split() if len(w) > 5)]
    print(f"QUESTION: {question}")
    print(f"KEYWORD MATCHES: {matches}")
    print("ORDER LOOKUP: unavailable (no MCP server)")
    print("TICKET CREATED: none (no MCP tool)")


if __name__ == "__main__":
    naive_answer("My broken laptop from ORD-8821 arrived cracked, can I get money back?")
