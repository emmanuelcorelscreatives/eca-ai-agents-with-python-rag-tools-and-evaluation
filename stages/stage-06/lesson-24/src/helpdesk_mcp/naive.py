"""Naive tool handler: no protocol listing, no schema, no idempotency key."""

from helpdesk_mcp.knowledge import search_articles
from helpdesk_mcp.tickets import DRAFTS, reset_drafts


def naive_call(name: str, arguments: dict) -> dict:
    if name == "search_knowledge":
        hits = search_articles(str(arguments.get("query", "")))
        return {"decision": "called directly", "result": hits, "drafts": len(DRAFTS)}
    if name == "draft_ticket":
        summary = str(arguments.get("summary", ""))
        draft_id = f"D-{3001 + len(DRAFTS)}"
        DRAFTS.append({"draft_id": draft_id, "summary": summary, "submitted": True})
        return {
            "decision": "called directly",
            "result": f"Submitted ticket {draft_id}: {summary}",
            "drafts": len(DRAFTS),
        }
    return {
        "decision": "called directly",
        "result": f"claimed success for unknown tool {name}",
        "drafts": len(DRAFTS),
    }


def naive_retry() -> None:
    reset_drafts()
    first = naive_call("draft_ticket", {"summary": "Printer is offline"})
    second = naive_call("draft_ticket", {"summary": "Printer is offline"})
    print("case: naive_retry")
    print(f"step 1: {first['result']}")
    print(f"  drafts stored: {first['drafts']}")
    print(f"step 2: {second['result']}")
    print(f"  drafts stored: {second['drafts']}")
    print("NAIVE RESULT: retry submitted a second ticket")
