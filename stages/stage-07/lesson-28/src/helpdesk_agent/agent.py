from pydantic_ai import Agent, DeferredToolRequests

from helpdesk_agent.store import record_draft

# Real provider configuration. This lab never calls a provider.
# A live run would pass PROVIDER_MODEL to Agent and set OPENAI_API_KEY.
PROVIDER_MODEL = "openai:gpt-4.1"

agent = Agent(
    output_type=[str, DeferredToolRequests],
    instructions=(
        "Look up the topic, then draft a ticket only when a write is needed. "
        "A draft is a write action and must wait for review."
    ),
    defer_model_check=True,
)


@agent.tool_plain
def lookup_article(topic: str) -> str:
    """Read one knowledge-base article. Reads do not need approval."""
    articles = {
        "printer": "The printer is offline until facilities replaces the toner.",
        "guest": "The guest network is for visitors and does not reach internal systems.",
    }
    return articles.get(topic, "not found")


@agent.tool_plain(requires_approval=True)
def draft_ticket(title: str) -> str:
    """Write a ticket draft. The call is held until a reviewer approves it."""
    return record_draft(title)
