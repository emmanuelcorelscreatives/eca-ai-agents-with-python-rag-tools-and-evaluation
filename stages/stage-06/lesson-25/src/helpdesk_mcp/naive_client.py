"""A client that guesses tool names and resource URIs instead of discovering them."""


def naive_guess() -> None:
    guessed_tool = "lookup_article"
    guessed_uri = "helpdesk://articles"
    published_tools = {"search_knowledge", "draft_ticket"}
    published_resources = {
        "helpdesk://knowledge/catalog",
        "helpdesk://policy/drafts",
    }
    print("case: naive_guess")
    print(f"guessed tool: {guessed_tool}")
    if guessed_tool not in published_tools:
        print(f"tool error: unknown tool {guessed_tool}")
    print(f"guessed resource: {guessed_uri}")
    if guessed_uri not in published_resources:
        print(f"resource error: unknown resource {guessed_uri}")
    print("NAIVE RESULT: guessed names were not discovered from the server")
