import json
from pathlib import Path

from helpdesk_retries.loop import content_errors, run_loop
from helpdesk_retries.models import Answer
from helpdesk_retries.scripted import load_case

ROOT = Path(__file__).resolve().parents[1]


def test_refusal_stops_without_retry():
    outcome = run_loop(load_case("refusal.json"))
    assert outcome.status == "refused"
    assert outcome.attempts == 1
    assert any("REFUSED" in line for line in outcome.log)


def test_truncation_retries_then_accepts():
    outcome = run_loop(load_case("truncated_then_valid.json"))
    assert outcome.status == "accepted"
    assert outcome.attempts == 2
    assert any("TRUNCATED" in line for line in outcome.log)


def test_validation_failure_retries_then_accepts():
    outcome = run_loop(load_case("invalid_then_valid.json"))
    assert outcome.status == "accepted"
    assert outcome.attempts == 2
    assert any("VALIDATION FAILED" in line for line in outcome.log)


def test_well_formed_wrong_citation_is_rejected():
    outcome = run_loop(load_case("well_formed_wrong.json"))
    assert outcome.status == "gave_up"
    assert any("SCHEMA PASSED, CONTENT REJECTED" in line for line in outcome.log)


def test_wrong_content_then_true_citation_is_accepted():
    outcome = run_loop(load_case("wrong_then_true.json"))
    assert outcome.status == "accepted"
    assert outcome.attempts == 2


def test_bounded_retries_give_up_at_three():
    outcome = run_loop(load_case("always_invalid.json"))
    assert outcome.status == "gave_up"
    assert outcome.attempts == 3
    assert any("bounded at 3" in line for line in outcome.log)


def test_valid_true_answer_is_accepted_on_first_attempt():
    outcome = run_loop(load_case("valid_true.json"))
    assert outcome.status == "accepted"
    assert outcome.attempts == 1


def test_content_check_requires_quote_to_match_span():
    payload = json.loads(load_case("well_formed_wrong.json")[0]["content"])
    answer = Answer.model_validate(payload)
    sources = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / "sources").glob("*.txt")}
    errors = content_errors(answer, sources)
    assert errors
    assert "does not match the quote" in errors[0]


def test_unknown_source_is_a_content_error():
    answer = Answer.model_validate(
        {
            "text": "Reset the profile.",
            "citations": [
                {
                    "source_id": "missing-policy",
                    "quote": "reset the saved profile and sign in again",
                    "start": 67,
                    "end": 108,
                }
            ],
            "confidence": 0.5,
            "abstained": False,
        }
    )
    sources = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / "sources").glob("*.txt")}
    errors = content_errors(answer, sources)
    assert errors == ["unknown source_id missing-policy"]


def test_max_attempts_never_reads_a_fourth_reply():
    replies = load_case("always_invalid.json")
    assert len(replies) == 4
    outcome = run_loop(replies, max_attempts=3)
    assert outcome.attempts == 3
    assert outcome.status == "gave_up"
