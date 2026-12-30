import asyncio
import sys

from mcp import Client, StdioServerParameters

from helpdesk_mcp.naive import naive_call
from helpdesk_mcp.tickets import DRAFTS, draft_ticket, reset_drafts


def text_of(result) -> str:
    return " ".join(getattr(block, "text", "") or "" for block in result.content)


async def call_server(calls):
    params = StdioServerParameters(command=sys.executable, args=["-m", "helpdesk_mcp.server"])
    outputs = []
    async with Client(params) as client:
        listed = await client.list_tools()
        for name, arguments in calls:
            result = await client.call_tool(name, arguments)
            outputs.append((result.is_error, text_of(result)))
    return listed, outputs


def test_naive_retry_submits_two_tickets():
    reset_drafts()
    naive_call("draft_ticket", {"summary": "Printer is offline"})
    naive_call("draft_ticket", {"summary": "Printer is offline"})
    assert len(DRAFTS) == 2
    assert DRAFTS[0]["submitted"] is True
    assert DRAFTS[1]["draft_id"] == "D-3002"


def test_naive_unknown_tool_claims_success():
    reset_drafts()
    result = naive_call("close_ticket", {"ticket_id": "T-1042"})
    assert result["result"] == "claimed success for unknown tool close_ticket"


def test_list_tools_exposes_search_and_draft():
    listed, _ = asyncio.run(call_server([]))
    names = [tool.name for tool in listed.tools]
    assert names == ["search_knowledge", "draft_ticket"]
    search = listed.tools[0]
    draft = listed.tools[1]
    assert search.annotations.read_only_hint is True
    assert draft.annotations.read_only_hint is False
    assert draft.input_schema["required"] == ["summary", "idempotency_key"]


def test_search_returns_guest_wifi_article():
    _, outputs = asyncio.run(call_server([("search_knowledge", {"query": "guest"})]))
    assert outputs[0][0] is False
    assert "KB-01 Guest Wi-Fi" in outputs[0][1]
    assert "does not reach internal systems" in outputs[0][1]


def test_draft_stores_unsubmitted_draft():
    _, outputs = asyncio.run(call_server([
        ("draft_ticket", {"summary": "Printer is offline", "idempotency_key": "draft-1"}),
    ]))
    assert outputs[0][1] == "drafted: Drafted ticket D-3001: Printer is offline | drafts stored: 1"


def test_retry_replays_same_draft():
    _, outputs = asyncio.run(call_server([
        ("draft_ticket", {"summary": "Printer is offline", "idempotency_key": "draft-1"}),
        ("draft_ticket", {"summary": "Printer is offline", "idempotency_key": "draft-1"}),
    ]))
    assert outputs[1][1] == "replayed: Drafted ticket D-3001: Printer is offline | drafts stored: 1"


def test_missing_key_is_rejected():
    _, outputs = asyncio.run(call_server([("draft_ticket", {"summary": "Printer is offline"})]))
    assert outputs[0][0] is True
    assert "idempotency_key" in outputs[0][1]
    assert "Field required" in outputs[0][1]


def test_wrong_type_is_rejected():
    _, outputs = asyncio.run(call_server([
        ("draft_ticket", {"summary": 7, "idempotency_key": "draft-2"}),
    ]))
    assert outputs[0][0] is True
    assert "valid string" in outputs[0][1]


def test_same_key_different_summary_is_rejected():
    _, outputs = asyncio.run(call_server([
        ("draft_ticket", {"summary": "Printer is offline", "idempotency_key": "draft-1"}),
        ("draft_ticket", {"summary": "Laptop will not boot", "idempotency_key": "draft-1"}),
    ]))
    assert outputs[1][1].startswith("rejected:")
    assert "drafts stored: 1" in outputs[1][1]


def test_draft_function_marks_draft_unsubmitted():
    reset_drafts()
    draft_ticket("Printer is offline", "draft-1")
    assert DRAFTS[0]["submitted"] is False
