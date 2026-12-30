"""Help-desk tools. lookup_policy is read-only. create_ticket writes."""

POLICIES = {
    "guest_wifi": "The guest network is for visitors and does not reach internal systems.",
}

TICKETS: list[dict] = []


def reset_tickets() -> None:
    TICKETS.clear()


def lookup_policy(topic: str) -> str:
    if topic not in POLICIES:
        return f"No policy is stored for topic {topic}."
    return POLICIES[topic]


def create_ticket(summary: str) -> str:
    ticket_id = f"T-{2001 + len(TICKETS)}"
    TICKETS.append({"ticket_id": ticket_id, "summary": summary})
    return f"Created ticket {ticket_id}: {summary}"
