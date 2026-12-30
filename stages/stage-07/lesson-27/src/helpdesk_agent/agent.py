from pydantic_ai import Agent, RunContext

from helpdesk_agent.deps import HelpDeskDeps
from helpdesk_agent.models import DeskAnswer

# Real provider configuration. This lab never calls a provider.
# A live run would pass PROVIDER_MODEL to Agent and set OPENAI_API_KEY.
PROVIDER_MODEL = "openai:gpt-4.1"

agent = Agent(
    deps_type=HelpDeskDeps,
    output_type=DeskAnswer,
    instructions=(
        "Look up the topic with lookup_article. "
        "Return a DeskAnswer whose answer comes from that lookup "
        "and whose source is the injected desk name."
    ),
    defer_model_check=True,
)


@agent.instructions
def desk_instructions(ctx: RunContext[HelpDeskDeps]) -> str:
    return f"The active desk is {ctx.deps.desk_name}."


@agent.tool
def lookup_article(ctx: RunContext[HelpDeskDeps], topic: str) -> str:
    """Return the knowledge-base article for one topic."""
    return ctx.deps.knowledge.get(topic, "not found")
