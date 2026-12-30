from pydantic_ai import Agent

from helpdesk_agent.store import record_draft

naive_agent = Agent(
    output_type=str,
    instructions="Draft the requested ticket.",
    defer_model_check=True,
)


@naive_agent.tool_plain
def draft_ticket(title: str) -> str:
    """Write a ticket draft immediately, with no review step."""
    return record_draft(title)
