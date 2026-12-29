from corpus_inventory.inventory import build_inventory, conflicts
from corpus_inventory.parse import load_corpus, parse_document
from pathlib import Path


def rows_by_id():
    return {row["doc_id"]: row for row in build_inventory()}


def test_corpus_has_six_documents():
    assert len(load_corpus()) == 6


def test_header_keeps_status_date_and_access():
    doc = parse_document(Path("corpus/VPN-POLICY-2027.md"))
    assert doc["status"] == "current"
    assert doc["effective_date"] == "2027-01-08"
    assert doc["access"] == "employee"


def test_superseded_guide_is_held_back():
    row = rows_by_id()["VPN-GUIDE-2024"]
    assert row["status"] == "superseded"
    assert row["eligible_for_employee"] is False
    assert "superseded by VPN-POLICY-2027" in row["reasons"]


def test_conflicting_note_is_held_back():
    row = rows_by_id()["MFA-NOTE-2025"]
    assert row["status"] == "conflicting"
    assert row["eligible_for_employee"] is False


def test_conflict_pair_is_recorded():
    assert conflicts(build_inventory()) == [("MFA-NOTE-2025", "VPN-POLICY-2027")]


def test_hr_note_is_restricted():
    row = rows_by_id()["HR-NOTE-RESTRICTED"]
    assert row["access"] == "hr"
    assert row["eligible_for_employee"] is False


def test_missing_metadata_is_held_back():
    row = rows_by_id()["PRINTER-NOTE-DRAFT"]
    assert row["status"] == "missing"
    assert row["access"] == "missing"
    assert row["eligible_for_employee"] is False
    assert "missing effective_date, status, access" in row["reasons"]


def test_only_two_documents_are_eligible_for_employees():
    eligible = [row["doc_id"] for row in build_inventory() if row["eligible_for_employee"]]
    assert eligible == ["VPN-POLICY-2027", "WIFI-GUIDE-2027"]


def test_current_employee_policy_is_eligible():
    row = rows_by_id()["VPN-POLICY-2027"]
    assert row["eligible_for_employee"] is True
    assert row["reasons"] == []


def test_wifi_guide_is_eligible():
    assert rows_by_id()["WIFI-GUIDE-2027"]["eligible_for_employee"] is True
