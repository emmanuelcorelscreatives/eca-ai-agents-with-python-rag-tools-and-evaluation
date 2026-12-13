AI Agents with Python: RAG, Tools and Evaluation — Lesson 45: Enforce an Allowlisted Dispatcher
Resource: dispatcher.py
Purpose: Complete, runnable example of an explicit help-desk tool dispatcher.

from collections.abc import Callable
from typing import Literal, TypedDict


class ToolResult(TypedDict):
    status: Literal["ok", "rejected"]
    data: object | None
    reason: str | None


def rejected(reason: str) -> ToolResult:
    return {"status": "rejected", "data": None, "reason": reason}


def dispatch(
    call: object,
    search: Callable[..., object],
    preview: Callable[..., object],
) -> ToolResult:
    if not isinstance(call, dict):
        return rejected("invalid_arguments")

    name = call.get("name")
    if name not in ("document_search", "ticket_draft"):
        return rejected("unknown_tool")

    args = call.get("arguments")
    if not isinstance(args, dict):
        return rejected("invalid_arguments")

    if name == "document_search":
        if args.get("operation") != "search":
            return rejected("unknown_operation")
        if set(args) != {"operation", "query"}:
            return rejected("invalid_arguments")
        query = args["query"]
        if not isinstance(query, str) or not query.strip():
            return rejected("invalid_arguments")
        return {"status": "ok", "data": search(query=query), "reason": None}

    if args.get("operation") != "create_preview":
        return rejected("unknown_operation")
    if set(args) != {"operation", "subject", "description"}:
        return rejected("invalid_arguments")
    subject = args["subject"]
    description = args["description"]
    if not isinstance(subject, str) or not subject.strip():
        return rejected("invalid_arguments")
    if not isinstance(description, str) or not description.strip():
        return rejected("invalid_arguments")
    return {
        "status": "ok",
        "data": preview(subject=subject, description=description),
        "reason": None,
    }


Verified course plan date: 2026-10-23