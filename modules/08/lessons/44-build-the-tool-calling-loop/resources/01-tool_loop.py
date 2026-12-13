AI Agents with Python: RAG, Tools and Evaluation — Lesson 44: Build the Tool-Calling Loop
Resource: tool_loop.py
Purpose: A runnable, network-free Python example of one proposed call, validated dispatch, typed tool output, and a model continuation. The request and tool-result shapes follow the Responses function-calling interface. ([developers.openai.com](https://developers.openai.com/api/docs/guides/function-calling?utm_source=openai))

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class SearchArgs(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    query: str = Field(min_length=1, max_length=160)


class Passage(BaseModel):
    source_id: str
    text: str


class ToolResult(BaseModel):
    status: Literal["ok", "error"]
    passages: list[Passage] = Field(default_factory=list)
    error_code: str | None = None


TOOLS = [{
    "type": "function",
    "name": "search_docs",
    "description": "Search the synthetic help-desk note.",
    "strict": True,
    "parameters": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search words"}
        },
        "required": ["query"],
        "additionalProperties": False,
    },
}]


def search_docs(query: str) -> list[Passage]:
    note = "Synthetic example: To report a locked account, contact the help desk."
    if "locked account" in query.lower():
        return [Passage(source_id="demo-1", text=note)]
    return []


def dispatch(item) -> ToolResult:
    if item.name != "search_docs":
        return ToolResult(status="error", error_code="UNSUPPORTED_CALL")
    try:
        args = SearchArgs.model_validate_json(item.arguments)
    except ValidationError:
        return ToolResult(status="error", error_code="INVALID_ARGUMENTS")
    try:
        passages = search_docs(args.query)
        return ToolResult(status="ok", passages=passages)
    except Exception:
        return ToolResult(status="error", error_code="TOOL_FAILED")


class FakeResponses:
    def create(self, **request):
        if "previous_response_id" not in request:
            return SimpleNamespace(
                id="response-demo-1",
                output=[SimpleNamespace(
                    type="function_call",
                    name="search_docs",
                    arguments='{"query":"locked account"}',
                    call_id="call-demo-1",
                )],
                output_text="",
            )
        result = json.loads(request["input"][0]["output"])
        if result["status"] == "ok" and result["passages"]:
            text = result["passages"][0]["text"]
        elif result["status"] == "error":
            text = "Tool error: " + result["error_code"]
        else:
            text = "No passage found in the synthetic note."
        return SimpleNamespace(output=[], output_text=text)


class FakeClient:
    def __init__(self):
        self.responses = FakeResponses()


def run_cycle(client, model: str, user_text: str) -> tuple[list[dict], str]:
    first = client.responses.create(
        model=model,
        input=user_text,
        tools=TOOLS,
        tool_choice="auto",
        parallel_tool_calls=False,
    )
    calls = [item for item in first.output if item.type == "function_call"]
    if not calls:
        return [], first.output_text
    if len(calls) != 1:
        raise ValueError("Expected one proposed call in this example")

    item = calls[0]
    result = dispatch(item)
    tool_input = {
        "type": "function_call_output",
        "call_id": item.call_id,
        "output": result.model_dump_json(),
    }
    second = client.responses.create(
        model=model,
        previous_response_id=first.id,
        input=[tool_input],
        tools=TOOLS,
        tool_choice="none",
    )
    return [tool_input], second.output_text


if __name__ == "__main__":
    tool_items, continuation = run_cycle(
        FakeClient(), "fake-model", "What should I do about a locked account?"
    )
    print(json.dumps(tool_items, indent=2))
    print(continuation)


Verified course plan date: 2026-10-23