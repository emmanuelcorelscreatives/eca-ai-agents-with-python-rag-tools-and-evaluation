"""Offline Lesson 28 demos. FunctionModel never calls a provider."""

import argparse
import os

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
os.environ.setdefault("PYDANTIC_AI_NO_VERSION_CHECK", "1")

import pydantic_ai
from pydantic_ai import DeferredToolRequests, DeferredToolResults, ToolApproved, ToolDenied
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import FunctionModel

from helpdesk_agent.agent import PROVIDER_MODEL, agent
from helpdesk_agent.naive import naive_agent
from helpdesk_agent.store import WRITES, reset_writes


def review_script(messages, info):
    last = messages[-1]
    returns = [p for p in last.parts if getattr(p, "part_kind", "") == "tool-return"]
    if not returns:
        return ModelResponse(parts=[ToolCallPart("lookup_article", {"topic": "printer"})])
    if returns[0].tool_name == "lookup_article":
        return ModelResponse(parts=[ToolCallPart("draft_ticket", {"title": "Printer offline"})])
    return ModelResponse(parts=[TextPart(f"finished: {returns[0].content}")])


def naive_script(messages, info):
    last = messages[-1]
    returns = [p for p in last.parts if getattr(p, "part_kind", "") == "tool-return"]
    if returns:
        return ModelResponse(parts=[TextPart("Ticket drafted without review.")])
    return ModelResponse(parts=[ToolCallPart("draft_ticket", {"title": "Printer offline"})])


def hold_write():
    with agent.override(model=FunctionModel(review_script)):
        return agent.run_sync("Check the printer and draft a ticket")


def case_naive() -> None:
    reset_writes()
    with naive_agent.override(model=FunctionModel(naive_script)):
        result = naive_agent.run_sync("Draft a ticket for the printer")
    print("NAIVE OUTPUT:", result.output)
    print("writes:", len(WRITES))
    print("write log:", WRITES)
    print("NAIVE RESULT: write executed before any review")


def case_hold() -> None:
    reset_writes()
    result = hold_write()
    print("HOLD OUTPUT TYPE:", type(result.output).__name__)
    if isinstance(result.output, DeferredToolRequests):
        pending = result.output.approvals[0]
        print("pending tool:", pending.tool_name)
        print("pending args:", pending.args)
        print("approval requests:", len(result.output.approvals))
    print("writes:", len(WRITES))
    print("HOLD RESULT: write held for review")


def case_approve() -> None:
    reset_writes()
    held = hold_write()
    call_id = held.output.approvals[0].tool_call_id
    print("writes before approval:", len(WRITES))
    decisions = DeferredToolResults(approvals={call_id: ToolApproved()})
    with agent.override(model=FunctionModel(review_script)):
        result = agent.run_sync(
            message_history=held.all_messages(),
            deferred_tool_results=decisions,
        )
    print("APPROVE OUTPUT:", result.output)
    print("writes:", len(WRITES))
    print("write log:", WRITES)
    print("APPROVE RESULT: approved write executed")


def case_deny() -> None:
    reset_writes()
    held = hold_write()
    call_id = held.output.approvals[0].tool_call_id
    print("writes before denial:", len(WRITES))
    decisions = DeferredToolResults(
        approvals={call_id: ToolDenied("Reviewer denied the printer ticket.")}
    )
    with agent.override(model=FunctionModel(review_script)):
        result = agent.run_sync(
            message_history=held.all_messages(),
            deferred_tool_results=decisions,
        )
    print("DENY OUTPUT:", result.output)
    print("writes:", len(WRITES))
    print("DENY RESULT: denied write was not executed")


def case_provider() -> None:
    print("provider model:", PROVIDER_MODEL)
    print("lab model: FunctionModel")
    print("provider called: no")
    print("OPENAI_API_KEY required for a live run: yes")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--case",
        required=True,
        choices=["naive", "hold", "approve", "deny", "provider", "version"],
    )
    args = parser.parse_args()
    if args.case == "version":
        print("pydantic-ai", pydantic_ai.__version__)
    elif args.case == "naive":
        case_naive()
    elif args.case == "hold":
        case_hold()
    elif args.case == "approve":
        case_approve()
    elif args.case == "deny":
        case_deny()
    elif args.case == "provider":
        case_provider()


if __name__ == "__main__":
    main()
