from grounded.decide import (
    ABSTAIN_TEXT,
    AMBIGUOUS_QUERY,
    CLEAR_QUERY,
    CLARIFY_TEXT,
    CONFLICT_QUERY,
    NO_EVIDENCE_QUERY,
    decide,
    naive_conflict_answer,
    query_is_ambiguous,
)


def test_naive_conflict_quotes_the_stale_password_policy():
    record = naive_conflict_answer("employee")
    assert record["chunk_id"] == "wifi-staff-2025"
    assert "shared 2025 password" in record["answer"]
    assert record["citation"].startswith("[wifi-staff-2025:")


def test_staff_wifi_question_is_a_conflict():
    report = decide(CONFLICT_QUERY, "employee")
    assert report["status"] == "conflict"
    assert report["answer"] == "withheld"
    assert report["citation"] == "none"
    ids = {item["chunk_id"] for item in report["conflicts"]}
    assert ids == {"wifi-staff", "wifi-staff-2025"}


def test_ambiguous_wifi_question_asks_a_clarifying_question():
    assert query_is_ambiguous(AMBIGUOUS_QUERY)
    report = decide(AMBIGUOUS_QUERY, "employee")
    assert report["status"] == "clarify"
    assert report["answer"] == CLARIFY_TEXT
    assert report["citation"] == "none"


def test_parking_question_abstains():
    report = decide(NO_EVIDENCE_QUERY, "employee")
    assert report["status"] == "abstain"
    assert report["answer"] == ABSTAIN_TEXT
    assert report["citation"] == "none"


def test_guest_network_question_is_answered():
    report = decide(CLEAR_QUERY, "employee")
    assert report["status"] == "answer"
    assert report["answer"] == "The guest network is for visitors and does not reach internal systems."
    assert report["citation"].startswith("[wifi-guest:")


def test_staff_question_is_not_treated_as_ambiguous():
    assert not query_is_ambiguous(CONFLICT_QUERY)


def test_contractor_cannot_see_staff_policies_and_abstains():
    report = decide(CONFLICT_QUERY, "contractor")
    assert "wifi-staff" not in report["retrieved"]
    assert "wifi-staff-2025" not in report["retrieved"]
    assert report["status"] == "abstain"
    assert report["answer"] == ABSTAIN_TEXT


def test_clear_question_is_not_ambiguous():
    assert not query_is_ambiguous(CLEAR_QUERY)
