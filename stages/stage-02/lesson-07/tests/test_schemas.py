import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from helpdesk_schemas.models import Answer, Citation, Ticket

SAMPLES = Path(__file__).resolve().parents[1] / "samples"


def read(name: str) -> str:
    return (SAMPLES / name).read_text(encoding="utf-8")


def test_valid_answer_keeps_citation_span():
    answer = Answer.model_validate_json(read("valid_answer.json"))
    assert answer.citations[0].source_id == "vpn-reset-policy"
    assert answer.citations[0].start == 18
    assert answer.citations[0].end == 66
    assert answer.confidence == 0.91


def test_grounded_answer_requires_citation():
    with pytest.raises(ValidationError, match="at least one citation"):
        Answer.model_validate_json(read("missing_citation.json"))


def test_confidence_word_is_rejected():
    with pytest.raises(ValidationError) as exc:
        Answer.model_validate_json(read("bad_confidence.json"))
    assert exc.value.errors()[0]["loc"] == ("confidence",)


def test_extra_field_is_rejected():
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        Answer.model_validate_json(read("extra_field.json"))


def test_confidence_above_one_is_rejected():
    data = json.loads(read("valid_answer.json"))
    data["confidence"] = 1.4
    with pytest.raises(ValidationError):
        Answer.model_validate(data)


def test_citation_end_must_follow_start():
    with pytest.raises(ValidationError, match="end must be greater than start"):
        Citation(source_id="vpn-reset-policy", quote="Reset profile", start=20, end=20)


def test_abstention_without_citations_is_valid():
    answer = Answer(text="I do not have verified evidence for that request.", citations=[], confidence=0.2, abstained=True)
    assert answer.abstained is True
    assert answer.citations == []


def test_abstention_with_citation_is_rejected():
    data = json.loads(read("valid_answer.json"))
    data["abstained"] = True
    with pytest.raises(ValidationError, match="must not cite"):
        Answer.model_validate(data)


def test_valid_ticket_nests_answer():
    ticket = Ticket.model_validate_json(read("valid_ticket.json"))
    assert ticket.ticket_id == "HD-1042"
    assert ticket.category.value == "vpn"
    assert ticket.answer.citations[0].source_id == "vpn-reset-policy"


def test_bad_ticket_reports_three_errors():
    with pytest.raises(ValidationError) as exc:
        Ticket.model_validate_json(read("bad_ticket.json"))
    assert exc.value.error_count() == 3


def test_unknown_category_is_rejected():
    data = json.loads(read("valid_ticket.json"))
    data["category"] = "payroll"
    with pytest.raises(ValidationError):
        Ticket.model_validate(data)


def test_loose_parser_accepts_missing_citation():
    import importlib.util
    path = Path(__file__).resolve().parents[1] / "naive" / "loose_parser.py"
    spec = importlib.util.spec_from_file_location("loose_parser", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    result = module.loose_parse(read("loose_missing_citation.json"))
    assert result.startswith("ACCEPTED:")
