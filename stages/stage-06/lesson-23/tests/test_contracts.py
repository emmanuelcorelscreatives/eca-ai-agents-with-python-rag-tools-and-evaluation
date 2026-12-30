from contracts.contracts import IDEMPOTENCY_STORE, naive_call, reset_state, safe_call, validate_arguments
from contracts.tools import TICKETS


def test_naive_retry_creates_two_tickets():
    reset_state()
    naive_call("create_ticket", {"summary": "Printer is offline"})
    naive_call("create_ticket", {"summary": "Printer is offline"})
    assert len(TICKETS) == 2
    assert TICKETS[0]["ticket_id"] == "T-2001"
    assert TICKETS[1]["ticket_id"] == "T-2002"


def test_safe_retry_replays_first_ticket():
    reset_state()
    call = {"summary": "Printer is offline", "idempotency_key": "retry-1"}
    first = safe_call("create_ticket", call)
    second = safe_call("create_ticket", dict(call))
    assert first["decision"] == "executed write"
    assert second["decision"] == "replayed"
    assert second["observation"] == "Created ticket T-2001: Printer is offline"
    assert len(TICKETS) == 1


def test_missing_idempotency_key_is_rejected():
    reset_state()
    result = safe_call("create_ticket", {"summary": "Printer is offline"})
    assert result["observation"] == "rejected: missing argument idempotency_key"
    assert len(TICKETS) == 0


def test_wrong_type_is_rejected():
    reset_state()
    result = safe_call("create_ticket", {"summary": 7, "idempotency_key": "retry-2"})
    assert result["observation"] == "rejected: argument summary must be text"
    assert len(TICKETS) == 0


def test_extra_argument_is_rejected():
    reset_state()
    result = safe_call(
        "create_ticket",
        {"summary": "Printer is offline", "idempotency_key": "retry-3", "priority": "high"},
    )
    assert result["observation"] == "rejected: unexpected argument priority"
    assert len(TICKETS) == 0


def test_read_only_lookup_does_not_write():
    reset_state()
    result = safe_call("lookup_policy", {"topic": "guest_wifi"})
    assert result["decision"] == "executed read-only"
    assert result["observation"] == "The guest network is for visitors and does not reach internal systems."
    assert len(TICKETS) == 0


def test_same_key_different_summary_is_rejected():
    reset_state()
    safe_call("create_ticket", {"summary": "Printer is offline", "idempotency_key": "retry-1"})
    result = safe_call("create_ticket", {"summary": "Laptop will not boot", "idempotency_key": "retry-1"})
    assert result["decision"] == "rejected"
    assert "different summary" in result["observation"]
    assert len(TICKETS) == 1


def test_new_key_creates_second_ticket():
    reset_state()
    safe_call("create_ticket", {"summary": "Printer is offline", "idempotency_key": "retry-1"})
    result = safe_call("create_ticket", {"summary": "Laptop will not boot", "idempotency_key": "retry-4"})
    assert result["observation"] == "Created ticket T-2002: Laptop will not boot"
    assert len(TICKETS) == 2


def test_read_tool_rejects_idempotency_key_as_extra():
    problem = validate_arguments("lookup_policy", {"topic": "guest_wifi", "idempotency_key": "retry-1"})
    assert problem == "unexpected argument idempotency_key"


def test_empty_summary_is_rejected():
    problem = validate_arguments("create_ticket", {"summary": "  ", "idempotency_key": "retry-5"})
    assert problem == "argument summary must not be empty"
