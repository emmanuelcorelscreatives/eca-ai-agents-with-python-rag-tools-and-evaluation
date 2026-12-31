from trace_lab.sanitize import sanitize_text
from trace_lab.tracing import load_request, naive_log, run_traced_agent, sanitized_log


def test_request_contains_email_phone_and_card():
    message = load_request()["user_message"]
    assert "ada.lovelace@example.com" in message
    assert "+234 801 234 5678" in message
    assert "4111 1111 1111 1111" in message


def test_naive_log_keeps_personal_data():
    line = naive_log(load_request())
    assert "ada.lovelace@example.com" in line
    assert "+234 801 234 5678" in line
    assert "4111 1111 1111 1111" in line


def test_sanitized_log_redacts_email_phone_and_card():
    line = sanitized_log(load_request())
    assert "ada.lovelace@example.com" not in line
    assert "+234 801 234 5678" not in line
    assert "4111 1111 1111 1111" not in line
    assert "[REDACTED_EMAIL]" in line
    assert "[REDACTED_PHONE]" in line
    assert "[REDACTED_CARD]" in line
    assert "A-1042" in line


def test_trace_has_agent_chat_and_two_tool_spans():
    spans = run_traced_agent(sanitize=True)["spans"]
    assert [span["name"] for span in spans] == [
        "chat local-mock",
        "execute_tool lookup_order",
        "execute_tool check_refund_policy",
        "invoke_agent refund-agent",
    ]
    agent = spans[-1]
    assert agent["parent_span_id"] is None
    assert all(span["parent_span_id"] == agent["span_id"] for span in spans[:-1])
    assert len({span["trace_id"] for span in spans}) == 1


def test_raw_trace_keeps_the_email_in_the_chat_input():
    spans = run_traced_agent(sanitize=False)["spans"]
    chat = next(span for span in spans if span["name"] == "chat local-mock")
    assert "ada.lovelace@example.com" in chat["attributes"]["gen_ai.input.messages"]


def test_sanitized_trace_redacts_the_chat_input_and_keeps_tool_names():
    spans = run_traced_agent(sanitize=True)["spans"]
    chat = next(span for span in spans if span["name"] == "chat local-mock")
    message = chat["attributes"]["gen_ai.input.messages"]
    assert "ada.lovelace@example.com" not in message
    assert "[REDACTED_EMAIL]" in message
    assert "[REDACTED_PHONE]" in message
    assert "[REDACTED_CARD]" in message
    tools = [span["attributes"].get("gen_ai.tool.name") for span in spans if span["name"].startswith("execute_tool")]
    assert tools == ["lookup_order", "check_refund_policy"]
    assert sanitize_text("order A-1042") == "order A-1042"
