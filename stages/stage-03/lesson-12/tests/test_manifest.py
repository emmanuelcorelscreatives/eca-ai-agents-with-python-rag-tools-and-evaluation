from pathlib import Path

from corpus_manifest.manifest import build_manifest, verify_manifest

CORPUS = Path(__file__).resolve().parents[1] / "corpus"


def entry(doc_id):
    return next(d for d in build_manifest(CORPUS)["documents"] if d["doc_id"] == doc_id)


def test_six_documents_are_recorded():
    manifest = build_manifest(CORPUS)
    assert manifest["document_count"] == 6


def test_two_documents_are_included():
    manifest = build_manifest(CORPUS)
    assert manifest["included_count"] == 2
    assert manifest["held_back_count"] == 4


def test_current_vpn_policy_is_included_with_version():
    doc = entry("VPN-POLICY-2027")
    assert doc["eligible"] is True
    assert doc["version"] == "2027.1"
    assert doc["access"] == "employee"
    assert len(doc["sha256"]) == 64


def test_wifi_guide_is_included():
    assert entry("WIFI-GUIDE-2027")["eligible"] is True


def test_superseded_guide_is_held_back():
    doc = entry("VPN-GUIDE-2024")
    assert doc["eligible"] is False
    assert "superseded by VPN-POLICY-2027" in doc["reasons"]


def test_conflicting_note_is_held_back():
    doc = entry("MFA-NOTE-2025")
    assert doc["eligible"] is False
    assert "conflicts with a current policy" in doc["reasons"]


def test_restricted_note_is_held_back():
    doc = entry("HR-NOTE-RESTRICTED")
    assert doc["eligible"] is False
    assert "restricted to hr" in doc["reasons"]


def test_unlabeled_draft_is_held_back():
    doc = entry("PRINTER-NOTE-DRAFT")
    assert doc["eligible"] is False
    assert any(reason.startswith("missing ") for reason in doc["reasons"])


def test_manifest_hash_is_reproducible():
    first = build_manifest(CORPUS)["manifest_sha256"]
    second = build_manifest(CORPUS)["manifest_sha256"]
    assert first == second
    assert len(first) == 64


def test_verify_accepts_unchanged_corpus():
    manifest = build_manifest(CORPUS)
    assert verify_manifest(manifest, CORPUS) == []
