"""List and call the MCP tools over stdio, and show the naive handler first."""

import argparse
import asyncio
import json
import sys

from mcp import Client, StdioServerParameters

from helpdesk_mcp.naive import naive_call, naive_retry
from helpdesk_mcp.tickets import reset_drafts

CASES = [
    "naive_retry",
    "naive_unknown",
    "list_tools",
    "search",
    "draft",
    "draft_retry",
    "missing_key",
    "wrong_type",
    "key_conflict",
]


def text_of(result) -> str:
    parts = []
    for block in result.content:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    return " ".join(parts) if parts else str(result)


async def session(case: str) -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "helpdesk_mcp.server"],
    )
    async with Client(params) as client:
        if case == "list_tools":
            listed = await client.list_tools()
            print("case: list_tools")
            for tool in listed.tools:
                print(f"tool: {tool.name}")
                print(f"  description: {tool.description}")
                schema = tool.input_schema
                required = schema.get("required", [])
                props = schema.get("properties", {})
                print(f"  required: {', '.join(required)}")
                for key, spec in props.items():
                    print(f"  {key}: {spec.get('type', 'unknown')}")
                ann = tool.annotations
                if ann is not None:
                    print(f"  read_only_hint: {ann.read_only_hint}")
                    print(f"  idempotent_hint: {ann.idempotent_hint}")
            return

        calls = {
            "search": [("search_knowledge", {"query": "guest"})],
            "draft": [("draft_ticket", {"summary": "Printer is offline", "idempotency_key": "draft-1"})],
            "draft_retry": [
                ("draft_ticket", {"summary": "Printer is offline", "idempotency_key": "draft-1"}),
                ("draft_ticket", {"summary": "Printer is offline", "idempotency_key": "draft-1"}),
            ],
            "missing_key": [("draft_ticket", {"summary": "Printer is offline"})],
            "wrong_type": [("draft_ticket", {"summary": 7, "idempotency_key": "draft-2"})],
            "key_conflict": [
                ("draft_ticket", {"summary": "Printer is offline", "idempotency_key": "draft-1"}),
                ("draft_ticket", {"summary": "Laptop will not boot", "idempotency_key": "draft-1"}),
            ],
        }[case]
        print(f"case: {case}")
        for index, (name, arguments) in enumerate(calls, 1):
            result = await client.call_tool(name, arguments)
            flag = "error" if result.is_error else "ok"
            print(f"step {index}: {name} {json.dumps(arguments)}")
            print(f"  status: {flag}")
            print(f"  result: {text_of(result)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    if args.case == "naive_retry":
        naive_retry()
        return
    if args.case == "naive_unknown":
        reset_drafts()
        result = naive_call("close_ticket", {"ticket_id": "T-1042"})
        print("case: naive_unknown")
        print(f"decision: {result['decision']}")
        print(f"result: {result['result']}")
        print("NAIVE RESULT: unknown tool was reported as success")
        return
    asyncio.run(session(args.case))


if __name__ == "__main__":
    main()
