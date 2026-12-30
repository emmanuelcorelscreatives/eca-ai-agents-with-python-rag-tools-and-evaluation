"""Discover MCP tools and resources, then call only what the server published."""

import argparse
import asyncio
import json
import sys

from mcp import Client, StdioServerParameters

from helpdesk_mcp.naive_client import naive_guess

CASES = [
    "naive_guess",
    "discover_tools",
    "discover_resources",
    "read_catalog",
    "read_article",
    "read_missing",
    "read_unknown",
    "call_search",
    "refuse_unknown",
]


def text_of(result) -> str:
    parts = []
    for block in result.content:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    return " ".join(parts) if parts else str(result)


def resource_text(result) -> str:
    parts = []
    for block in result.contents:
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
        print(f"case: {case}")
        if case == "discover_tools":
            listed = await client.list_tools()
            print(f"tools discovered: {len(listed.tools)}")
            for tool in listed.tools:
                required = tool.input_schema.get("required", [])
                ann = tool.annotations
                read_only = None if ann is None else ann.read_only_hint
                print(f"tool: {tool.name}")
                print(f"  required: {', '.join(required)}")
                print(f"  read_only_hint: {read_only}")
            return

        if case == "discover_resources":
            listed = await client.list_resources()
            templates = await client.list_resource_templates()
            print(f"resources discovered: {len(listed.resources)}")
            for resource in listed.resources:
                print(f"resource: {resource.uri}")
                print(f"  name: {resource.name}")
                print(f"  mime_type: {resource.mime_type}")
            print(f"templates discovered: {len(templates.resource_templates)}")
            for template in templates.resource_templates:
                print(f"template: {template.uri_template}")
                print(f"  name: {template.name}")
            return

        if case in {"read_catalog", "read_article", "read_missing", "read_unknown"}:
            uri = {
                "read_catalog": "helpdesk://knowledge/catalog",
                "read_article": "helpdesk://knowledge/KB-01",
                "read_missing": "helpdesk://knowledge/KB-99",
                "read_unknown": "helpdesk://articles",
            }[case]
            listed = await client.list_resources()
            known = {str(resource.uri) for resource in listed.resources}
            templates = await client.list_resource_templates()
            print(f"requested resource: {uri}")
            try:
                result = await client.read_resource(uri)
                print("status: ok")
                print(f"result: {resource_text(result)}")
            except Exception as exc:
                print("status: error")
                print(f"result: {exc}")
            print(f"static resources known: {len(known)}")
            print(f"templates known: {len(templates.resource_templates)}")
            return

        listed = await client.list_tools()
        names = [tool.name for tool in listed.tools]
        print(f"tools discovered: {', '.join(names)}")
        if case == "call_search":
            name = "search_knowledge"
            if name not in names:
                print(f"refused: {name} was not discovered")
                return
            result = await client.call_tool(name, {"query": "guest"})
            flag = "error" if result.is_error else "ok"
            print(f"call: {name} {json.dumps({'query': 'guest'})}")
            print(f"status: {flag}")
            print(f"result: {text_of(result)}")
            return

        name = "lookup_article"
        if name not in names:
            print(f"refused: {name} was not discovered")
            print("calls sent: 0")
            return
        result = await client.call_tool(name, {"query": "guest"})
        print(f"call: {name}")
        print(f"status: {'error' if result.is_error else 'ok'}")
        print(f"result: {text_of(result)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    if args.case == "naive_guess":
        naive_guess()
        return
    asyncio.run(session(args.case))


if __name__ == "__main__":
    main()
