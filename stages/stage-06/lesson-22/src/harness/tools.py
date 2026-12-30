"""Read-only help-desk tools the harness is allowed to call."""

POLICIES = {
    "guest_wifi": "The guest network is for visitors and does not reach internal systems.",
    "loaner_laptop": "Temporary workers receive loaner laptops only after signing equipment forms.",
}

TICKETS = {
    "T-1042": "Ticket T-1042 is open and waiting for the network team.",
}


def lookup_policy(topic: str) -> str:
    if topic not in POLICIES:
        return f"No policy is stored for topic {topic}."
    return POLICIES[topic]


def ticket_status(ticket_id: str) -> str:
    if ticket_id not in TICKETS:
        return f"No ticket is stored for id {ticket_id}."
    return TICKETS[ticket_id]


TOOLS = {
    "lookup_policy": {
        "fn": lookup_policy,
        "required": {"topic": str},
    },
    "ticket_status": {
        "fn": ticket_status,
        "required": {"ticket_id": str},
    },
}
