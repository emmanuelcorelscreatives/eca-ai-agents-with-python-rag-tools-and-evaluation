from guard.access import allowed_for_role, denied_for_role
from guard.bm25 import bm25_scores, load_chunks
from guard.dense import dense_scores
from guard.freshness import age_days, apply_freshness, freshness
from guard.rrf import reciprocal_rank_fusion


def fuse(query, chunks):
    return reciprocal_rank_fusion([
        (bm25_scores(query, chunks), "bm25"),
        (dense_scores(query, chunks), "cosine"),
    ])


def test_contractor_cannot_read_admin_breakglass():
    denied = denied_for_role(load_chunks(), "contractor")
    assert "vpn-breakglass" in [chunk["chunk_id"] for chunk in denied]


def test_open_ranking_puts_admin_chunk_first_for_home():
    fused = fuse("How can I work from home?", load_chunks())
    assert fused[0]["chunk_id"] == "vpn-breakglass"


def test_pre_retrieval_filter_removes_admin_chunk_before_ranking():
    eligible = allowed_for_role(load_chunks(), "contractor")
    assert "vpn-breakglass" not in [chunk["chunk_id"] for chunk in eligible]
    fused = fuse("How can I work from home?", eligible)
    assert fused[0]["chunk_id"] == "vpn-remote"
    assert "vpn-breakglass" not in [hit["chunk_id"] for hit in fused]


def test_admin_still_sees_breakglass():
    eligible = allowed_for_role(load_chunks(), "admin")
    fused = fuse("How can I work from home?", eligible)
    assert fused[0]["chunk_id"] == "vpn-breakglass"


def test_contractor_wifi_has_no_eligible_staff_guide():
    eligible = allowed_for_role(load_chunks(), "contractor")
    ids = [chunk["chunk_id"] for chunk in eligible]
    assert "wifi-staff" not in ids
    assert "wifi-staff-2025" not in ids
    assert fuse("office Wi-Fi staff", eligible) == []


def test_stale_wifi_guide_wins_fusion_before_freshness():
    eligible = allowed_for_role(load_chunks(), "employee")
    fused = fuse("office Wi-Fi staff", eligible)
    assert fused[0]["chunk_id"] == "wifi-staff-2025"
    assert fused[1]["chunk_id"] == "wifi-staff"


def test_freshness_boost_lifts_current_wifi_guide():
    eligible = allowed_for_role(load_chunks(), "employee")
    fused = fuse("office Wi-Fi staff", eligible)
    boosted = apply_freshness(fused, eligible)
    assert boosted[0]["chunk_id"] == "wifi-staff"
    assert boosted[1]["chunk_id"] == "wifi-staff-2025"
    assert boosted[0]["freshness"] > boosted[1]["freshness"]


def test_half_life_halves_freshness():
    assert abs(freshness("2026-07-19") - 0.5) < 0.01
    assert age_days("2027-01-15") == 0


def test_freshness_does_not_restore_a_filtered_chunk():
    eligible = allowed_for_role(load_chunks(), "contractor")
    fused = fuse("How can I work from home?", eligible)
    boosted = apply_freshness(fused, eligible)
    assert "vpn-breakglass" not in [hit["chunk_id"] for hit in boosted]


def test_unknown_role_is_rejected():
    try:
        allowed_for_role(load_chunks(), "visitor")
    except ValueError as exc:
        assert "unknown role" in str(exc)
    else:
        raise AssertionError("unknown role should fail")
