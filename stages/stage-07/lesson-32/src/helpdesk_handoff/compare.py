"""Offline comparison of four ways to route and hand off help-desk work in 2027."""

MATRIX = [
    {
        "framework": "Custom Harness",
        "routing": "Your own loop chooses the next function.",
        "handoff": "You write the envelope and the trace yourself.",
        "choose_when": "The flow is small and you want every step visible without a framework.",
    },
    {
        "framework": "PydanticAI",
        "routing": "A typed agent returns a structured result.",
        "handoff": "A second typed agent can receive that result.",
        "choose_when": "The result shape and dependencies must be validated.",
    },
    {
        "framework": "LangGraph",
        "routing": "A triage node returns Command goto to a specialist node.",
        "handoff": "The envelope stays in graph state, and checkpoints can save it.",
        "choose_when": "The workflow branches, pauses, or must resume after a crash.",
    },
    {
        "framework": "OpenAI Agents SDK",
        "routing": "An agent can hand off to another agent.",
        "handoff": "The handoff is a first-class agent transfer.",
        "choose_when": "The agents already run on that SDK and a handoff is the product feature.",
    },
]


def format_matrix() -> list[str]:
    lines = []
    for row in MATRIX:
        lines.append(f"FRAMEWORK: {row['framework']}")
        lines.append(f"ROUTING: {row['routing']}")
        lines.append(f"HANDOFF: {row['handoff']}")
        lines.append(f"CHOOSE WHEN: {row['choose_when']}")
    return lines
