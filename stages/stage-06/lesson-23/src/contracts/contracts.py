"""Typed tool contracts: schema, read-only versus write, and idempotency keys."""

from contracts.tools import TICKETS, create_ticket, lookup_policy, reset_tickets

CONTRACTS = {
    "lookup_policy": {
        "mode": "read",
        "required": {"topic": str},
        "idempotency_key": False,
    },
    "create_ticket": {
        "mode": "write",
        "required": {"summary": str},
        "idempotency_key": True,
    },
}

IDEMPOTENCY_STORE: dict[str, dict] = {}


def reset_state() -> None:
    reset_tickets()
    IDEMPOTENCY_STORE.clear()


def validate_arguments(name: str, arguments: dict) -> str | None:
    if name not in CONTRACTS:
        return f"unknown tool {name}"
    if not isinstance(arguments, dict):
        return "arguments must be an object"
    contract = CONTRACTS[name]
    required = dict(contract["required"])
    if contract["idempotency_key"]:
        required["idempotency_key"] = str
    missing = [key for key in required if key not in arguments]
    if missing:
        return "missing argument " + ", ".join(missing)
    extra = [key for key in arguments if key not in required]
    if extra:
        return "unexpected argument " + ", ".join(extra)
    for key, expected in required.items():
        if not isinstance(arguments[key], expected):
            return f"argument {key} must be text"
        if isinstance(arguments[key], str) and not arguments[key].strip():
            return f"argument {key} must not be empty"
    return None


def naive_call(name: str, arguments: dict) -> dict:
    """Run the tool with no schema check and no idempotency key."""
    if name == "create_ticket":
        observation = create_ticket(arguments.get("summary", ""))
    elif name == "lookup_policy":
        observation = lookup_policy(arguments.get("topic", ""))
    else:
        observation = f"claimed success for unregistered tool {name}"
    return {
        "decision": "executed without a contract",
        "observation": observation,
        "tickets": len(TICKETS),
    }


def safe_call(name: str, arguments: dict) -> dict:
    """Validate the contract, then execute or replay a stored write."""
    problem = validate_arguments(name, arguments)
    if problem is not None:
        return {
            "decision": "rejected",
            "observation": f"rejected: {problem}",
            "tickets": len(TICKETS),
        }
    contract = CONTRACTS[name]
    if contract["mode"] == "read":
        observation = lookup_policy(arguments["topic"])
        return {
            "decision": "executed read-only",
            "observation": observation,
            "tickets": len(TICKETS),
        }
    key = arguments["idempotency_key"]
    fingerprint = arguments["summary"]
    if key in IDEMPOTENCY_STORE:
        stored = IDEMPOTENCY_STORE[key]
        if stored["summary"] != fingerprint:
            return {
                "decision": "rejected",
                "observation": f"rejected: idempotency key {key} was already used with a different summary",
                "tickets": len(TICKETS),
            }
        return {
            "decision": "replayed",
            "observation": stored["observation"],
            "tickets": len(TICKETS),
        }
    observation = create_ticket(fingerprint)
    IDEMPOTENCY_STORE[key] = {"summary": fingerprint, "observation": observation}
    return {
        "decision": "executed write",
        "observation": observation,
        "tickets": len(TICKETS),
    }
