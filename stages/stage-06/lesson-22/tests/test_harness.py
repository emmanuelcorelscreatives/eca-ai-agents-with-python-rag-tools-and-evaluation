from harness.loop import naive_harness, run_harness, validate_call


def test_guest_wifi_executes_registered_tool_then_answers():
    record = run_harness("guest_wifi")
    assert record["status"] == "answered"
    assert record["steps"][0]["decision"] == "executed"
    assert record["steps"][0]["name"] == "lookup_policy"
    assert record["steps"][0]["observation"] == (
        "The guest network is for visitors and does not reach internal systems."
    )
    assert record["answer"] == (
        "The guest network is for visitors and does not reach internal systems."
    )


def test_naive_unknown_tool_claims_success():
    record = naive_harness("unknown_tool")
    assert record["steps"][0]["observation"] == "claimed success for unregistered tool reset_password"
    assert record["steps"][0]["decision"] == "executed without validation"


def test_harness_rejects_unknown_tool():
    record = run_harness("unknown_tool")
    assert record["steps"][0]["decision"] == "rejected"
    assert record["steps"][0]["observation"] == "rejected: unknown tool reset_password"
    assert record["status"] == "rejected"
    assert record["answer"] == "Rejected: unknown tool reset_password."


def test_missing_argument_is_rejected():
    record = run_harness("missing_argument")
    assert record["steps"][0]["observation"] == "rejected: missing argument topic"
    assert record["status"] == "rejected"
    assert record["answer"] == "Rejected: missing argument topic."


def test_wrong_type_is_rejected():
    record = run_harness("wrong_type")
    assert record["steps"][0]["observation"] == "rejected: argument topic must be text"
    assert record["status"] == "rejected"


def test_runaway_stops_at_step_budget():
    record = run_harness("runaway")
    assert record["status"] == "stopped"
    assert len(record["steps"]) == 3
    assert record["answer"] == "Stopped: the step budget is exhausted."
    assert record["reason"] == "step budget of 3 exhausted"


def test_naive_runaway_has_no_budget():
    record = naive_harness("runaway")
    assert record["status"] == "demo_stopped"
    assert len(record["steps"]) == 6


def test_ticket_status_case():
    record = run_harness("ticket")
    assert record["steps"][0]["name"] == "ticket_status"
    assert record["answer"] == "Ticket T-1042 is open and waiting for the network team."


def test_validate_rejects_extra_argument():
    problem = validate_call(
        {"type": "tool_call", "name": "lookup_policy", "arguments": {"topic": "guest_wifi", "role": "admin"}}
    )
    assert problem == "unexpected argument role"


def test_validate_accepts_registered_call():
    problem = validate_call(
        {"type": "tool_call", "name": "lookup_policy", "arguments": {"topic": "guest_wifi"}}
    )
    assert problem is None
