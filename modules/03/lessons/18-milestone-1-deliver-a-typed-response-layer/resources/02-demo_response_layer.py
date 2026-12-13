AI Agents with Python: RAG, Tools and Evaluation — Lesson 18: Milestone 1: Deliver a Typed Response Layer
Resource: demo_response_layer.py
Purpose: Runnable local cases that check success and each controlled-error path without a live provider call.

from response_layer import (
    ControlledError,
    ProviderReply,
    ProviderTransportError,
    Success,
    run_adapter,
)


good = ProviderReply(
    '{"state": "needs_information", "claims": [], '
    '"missing_information": ["Which device do you mean?"]}'
)


def timed_out() -> ProviderReply:
    raise TimeoutError()


def offline() -> ProviderReply:
    raise ProviderTransportError()


def show_result(result: Success | ControlledError) -> None:
    if isinstance(result, ControlledError):
        print("error", result.code, result.message)
    elif result.value.state == "needs_information":
        print("needs_information", result.value.missing_information)
    else:
        print("answer held for claim review")


cases = {
    "good": (lambda: good, "success"),
    "refusal": (lambda: ProviderReply(None, refusal=True), "refused"),
    "incomplete": (lambda: ProviderReply(None, incomplete=True), "incomplete"),
    "malformed": (lambda: ProviderReply('{"state":'), "invalid_output"),
    "wrong_type": (
        lambda: ProviderReply(
            '{"state": "needs_information", "claims": [], '
            '"missing_information": "Which device?"}'
        ),
        "invalid_output",
    ),
    "unexpected": (
        lambda: ProviderReply(
            '{"state": "needs_information", "claims": [], '
            '"missing_information": ["Which device?"], "extra": true}'
        ),
        "invalid_output",
    ),
    "empty": (lambda: ProviderReply("   "), "invalid_output"),
    "timeout": (timed_out, "timed_out"),
    "offline": (offline, "provider_unavailable"),
}


for name, (client, expected) in cases.items():
    result = run_adapter(client)
    actual = "success" if isinstance(result, Success) else result.code
    assert actual == expected, (name, actual, expected)
    print(name, end=": ")
    show_result(result)


Verified course plan date: 2026-10-23