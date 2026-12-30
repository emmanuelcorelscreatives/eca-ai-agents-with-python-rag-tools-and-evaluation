from helpdesk_handoff.compare import MATRIX
from helpdesk_handoff.graph import build_graph, start_state
from helpdesk_handoff.naive import answer_everything


def test_naive_never_hands_off():
    out = answer_everything("refund")
    assert out["specialist"] == "general"
    assert out["handoff"] is None
    assert out["trace"] == ["general"]


def test_refund_hands_off_to_billing():
    out = build_graph().invoke(start_state("refund", "T-100"))
    assert out["specialist"] == "billing"
    assert out["handoff"]["from"] == "triage"
    assert out["handoff"]["to"] == "billing"
    assert out["handoff"]["ticket_id"] == "T-100"
    assert out["trace"] == ["triage", "handoff:billing", "billing"]
    assert out["answer"] == "billing specialist handled refund for T-100"


def test_printer_hands_off_to_it():
    out = build_graph().invoke(start_state("printer", "T-200"))
    assert out["specialist"] == "it"
    assert out["handoff"]["to"] == "it"
    assert out["trace"] == ["triage", "handoff:it", "it"]


def test_unknown_hands_off_to_escalation():
    out = build_graph().invoke(start_state("unknown", "T-300"))
    assert out["specialist"] == "escalation"
    assert out["handoff"]["reason"] == "topic unknown belongs to escalation"
    assert out["trace"] == ["triage", "handoff:escalation", "escalation"]


def test_comparison_covers_four_frameworks():
    names = [row["framework"] for row in MATRIX]
    assert names == ["Custom Harness", "PydanticAI", "LangGraph", "OpenAI Agents SDK"]
    assert all(row["choose_when"] for row in MATRIX)
