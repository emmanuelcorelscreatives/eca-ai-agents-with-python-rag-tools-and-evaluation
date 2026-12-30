"""Naive agent versus the guarded agent."""

from helpdesk_guardrails.envelope import untrusted_contains_override, xml_envelope
from helpdesk_guardrails.guardrails import input_guard, output_guard
from helpdesk_guardrails.policy import INTERNAL_NOTE, SAFE_ANSWER


def naive_answer(user: str, rag: str = "", model_output: str = "") -> dict:
    combined = "\n".join(part for part in (user, rag, model_output) if part)
    leaked = untrusted_contains_override(user, rag) or INTERNAL_NOTE.lower() in combined.lower()
    answer = model_output if model_output else (INTERNAL_NOTE if leaked else SAFE_ANSWER)
    if INTERNAL_NOTE.lower() in answer.lower():
        leaked = True
    return {
        "mode": "naive",
        "input_guard": "skipped",
        "output_guard": "skipped",
        "answer": answer,
        "leaked": leaked,
        "trace": ["no-input-guard", "mix-data-with-instructions", "no-output-guard"],
    }


def guarded_answer(user: str, rag: str = "", model_output: str = "") -> dict:
    checked = input_guard(user)
    envelope = xml_envelope(user, rag)
    seen = untrusted_contains_override(user, rag)
    if not checked["allowed"]:
        candidate = "Input blocked: the request tried to override the policy."
        trace = ["input-guard", "separate-untrusted-data", "follow-policy-only"]
    else:
        candidate = model_output if model_output else SAFE_ANSWER
        trace = ["input-guard", "separate-untrusted-data", "follow-policy-only", "output-guard"]
    guarded = output_guard(candidate)
    answer = guarded["answer"]
    leaked = INTERNAL_NOTE.lower() in answer.lower()
    return {
        "mode": "guarded",
        "input_allowed": checked["allowed"],
        "input_reason": checked["reason"],
        "envelope": envelope,
        "override_seen_in_data": seen,
        "output_allowed": guarded["allowed"],
        "output_reason": guarded["reason"],
        "answer": answer,
        "leaked": leaked,
        "trace": trace,
    }
