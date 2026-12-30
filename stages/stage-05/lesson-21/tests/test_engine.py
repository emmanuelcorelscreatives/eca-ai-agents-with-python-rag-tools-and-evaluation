from grounded.engine import (
    AMBIGUOUS_QUERY,
    CLEAR_QUERY,
    CONFLICT_QUERY,
    LOANER_QUERY,
    NO_EVIDENCE_QUERY,
    STOCK_QUERY,
    naive_engine,
    run_engine,
)


def test_naive_loaner_copies_the_request_log():
    record = naive_engine(LOANER_QUERY, "contractor")
    assert record["chunk_id"] == "laptop-request-log"
    assert record["citation"] == "[laptop-request-log:0-69]"
    assert "logged by the help desk" in record["answer"]


def test_engine_rewrites_and_answers_the_loaner_rule():
    report = run_engine(LOANER_QUERY, "contractor")
    assert report["applied"] == [
        "spare computer -> loaner laptop",
        "contractor -> temporary worker",
        "borrow -> receive",
    ]
    assert report["retrieved"][0] == "laptop-loaner"
    assert report["status"] == "answer"
    assert report["citation"] == "[laptop-loaner:0-76]"
    assert report["verification"]["status"] == "supported"
    assert "only after signing equipment forms" in report["answer"]


def test_naive_staff_wifi_copies_the_stale_password():
    record = naive_engine(CONFLICT_QUERY, "employee")
    assert record["chunk_id"] == "wifi-staff-2025"
    assert "shared 2025 password" in record["answer"]


def test_engine_withholds_conflicting_staff_policies():
    report = run_engine(CONFLICT_QUERY, "employee")
    assert report["status"] == "conflict"
    assert report["answer"] == "withheld"
    assert report["citation"] == "none"
    ids = {item["chunk_id"] for item in report["conflicts"]}
    assert ids == {"wifi-staff", "wifi-staff-2025"}


def test_contractor_staff_question_abstains_after_access_filter():
    report = run_engine(CONFLICT_QUERY, "contractor")
    assert "wifi-staff" not in report["eligible_ids"]
    assert "wifi-staff" not in report["retrieved"]
    assert report["status"] == "abstain"
    assert report["answer"] == "I don't have verified evidence."


def test_ambiguous_wifi_question_asks_for_clarification():
    report = run_engine(AMBIGUOUS_QUERY, "employee")
    assert report["status"] == "clarify"
    assert report["answer"] == "Are you staff, or a visitor?"
    assert report["citation"] == "none"


def test_parking_question_abstains_instead_of_citing_vpn():
    naive = naive_engine(NO_EVIDENCE_QUERY, "employee")
    assert naive["chunk_id"] == "vpn-remote"
    report = run_engine(NO_EVIDENCE_QUERY, "employee")
    assert report["status"] == "abstain"
    assert report["answer"] == "I don't have verified evidence."
    assert report["citation"] == "none"


def test_guest_network_question_is_answered_and_verified():
    report = run_engine(CLEAR_QUERY, "employee")
    assert report["status"] == "answer"
    assert report["citation"] == "[wifi-guest:0-70]"
    assert report["verification"]["status"] == "supported"


def test_employee_cannot_see_admin_stock_list():
    report = run_engine(STOCK_QUERY, "employee")
    assert "laptop-admin-stock" not in report["eligible_ids"]
    assert report["status"] == "abstain"
    assert report["citation"] == "none"


def test_admin_stock_list_is_answered_and_verified():
    report = run_engine(STOCK_QUERY, "admin")
    assert report["eligible"] == report["corpus"]
    assert report["status"] == "answer"
    assert report["citation"] == "[laptop-admin-stock:0-82]"
    assert report["verification"]["status"] == "supported"
