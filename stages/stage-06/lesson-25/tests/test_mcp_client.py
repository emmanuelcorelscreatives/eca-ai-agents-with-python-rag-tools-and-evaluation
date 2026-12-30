import asyncio
import sys

from mcp import Client, StdioServerParameters

from helpdesk_mcp.naive_client import naive_guess


def run(coro):
    return asyncio.run(coro)


async def with_client(fn):
    params = StdioServerParameters(command=sys.executable, args=["-m", "helpdesk_mcp.server"])
    async with Client(params) as client:
        return await fn(client)


def test_discovers_two_tools():
    async def check(client):
        listed = await client.list_tools()
        return [tool.name for tool in listed.tools]

    assert run(with_client(check)) == ["search_knowledge", "draft_ticket"]


def test_discovers_resources_and_template():
    async def check(client):
        listed = await client.list_resources()
        templates = await client.list_resource_templates()
        return (
            [str(resource.uri) for resource in listed.resources],
            [template.uri_template for template in templates.resource_templates],
        )

    resources, templates = run(with_client(check))
    assert resources == ["helpdesk://knowledge/catalog", "helpdesk://policy/drafts"]
    assert templates == ["helpdesk://knowledge/{article_id}"]


def test_reads_catalog():
    async def check(client):
        result = await client.read_resource("helpdesk://knowledge/catalog")
        return result.contents[0].text

    assert run(with_client(check)) == "KB-01 Guest Wi-Fi | KB-02 Printer offline | KB-03 Loaner laptop"


def test_reads_article_template():
    async def check(client):
        result = await client.read_resource("helpdesk://knowledge/KB-01")
        return result.contents[0].text

    assert "KB-01 Guest Wi-Fi" in run(with_client(check))


def test_missing_article_is_reported():
    async def check(client):
        result = await client.read_resource("helpdesk://knowledge/KB-99")
        return result.contents[0].text

    assert run(with_client(check)) == "No knowledge article matched id KB-99."


def test_unknown_resource_errors():
    async def check(client):
        try:
            await client.read_resource("helpdesk://articles")
        except Exception as exc:
            return str(exc)
        return "no error"

    assert "Unknown resource: helpdesk://articles" in run(with_client(check))


def test_calls_discovered_search():
    async def check(client):
        names = [tool.name for tool in (await client.list_tools()).tools]
        assert "search_knowledge" in names
        result = await client.call_tool("search_knowledge", {"query": "guest"})
        return result.is_error, result.content[0].text

    is_error, text = run(with_client(check))
    assert is_error is False
    assert "KB-01 Guest Wi-Fi" in text


def test_unknown_tool_is_not_discovered():
    async def check(client):
        return [tool.name for tool in (await client.list_tools()).tools]

    assert "lookup_article" not in run(with_client(check))


def test_policy_resource():
    async def check(client):
        result = await client.read_resource("helpdesk://policy/drafts")
        return result.contents[0].text

    assert run(with_client(check)) == "A drafted ticket is stored and is not submitted."


def test_naive_guess_reports_failure(capsys):
    naive_guess()
    out = capsys.readouterr().out
    assert "unknown tool lookup_article" in out
    assert "unknown resource helpdesk://articles" in out
