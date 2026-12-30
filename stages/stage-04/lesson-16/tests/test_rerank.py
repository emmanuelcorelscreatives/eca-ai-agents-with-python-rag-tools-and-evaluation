from rerank.access import allowed_for_role, denied_for_role
from rerank.bm25 import load_chunks
from rerank.cross_encoder import pair_score, rerank
from rerank.demo import candidates_for

QUERY = "Can visitors join the staff Wi-Fi?"


def shortlist(role, query=QUERY, top=5):
    _chunks, _eligible, boosted = candidates_for(query, role)
    return boosted[:top]


def test_contractor_candidates_put_the_log_first():
    rows = shortlist("contractor")
    assert rows[0]["chunk_id"] == "wifi-visitor-log"
    assert "wifi-visitor" in [row["chunk_id"] for row in rows]


def test_contractor_rerank_promotes_the_visitor_rule():
    chunks = load_chunks()
    rows = rerank(QUERY, shortlist("contractor"), chunks)
    assert rows[0]["chunk_id"] == "wifi-visitor"
    assert rows[0]["candidate_rank"] == 3
    log = next(row for row in rows if row["chunk_id"] == "wifi-visitor-log")
    assert log["logged_only"] is True
    assert log["pair_score"] < rows[0]["pair_score"]


def test_reranker_does_not_restore_filtered_staff_guides():
    denied = {chunk["chunk_id"] for chunk in denied_for_role(load_chunks(), "contractor")}
    assert {"wifi-staff", "wifi-staff-2025", "vpn-breakglass"} <= denied
    chunks = load_chunks()
    rows = rerank(QUERY, shortlist("contractor"), chunks)
    assert denied.isdisjoint({row["chunk_id"] for row in rows})


def test_reranker_only_reorders_the_shortlist():
    chunks = load_chunks()
    before = shortlist("contractor")
    after = rerank(QUERY, before, chunks)
    assert {row["chunk_id"] for row in before} == {row["chunk_id"] for row in after}


def test_pair_score_rewards_a_permission_decision():
    answer = pair_score(QUERY, "A visitor is placed on the guest network and is not admitted to the employee wireless network.")
    logged = pair_score(QUERY, "Staff Wi-Fi join requests from visitors are logged by the help desk.")
    assert answer["decision"] is True
    assert logged["logged_only"] is True
    assert answer["pair_score"] == 5.0
    assert logged["pair_score"] == 1.0


def test_employee_still_sees_staff_guide_after_rerank():
    eligible = {chunk["chunk_id"] for chunk in allowed_for_role(load_chunks(), "employee")}
    assert "wifi-staff" in eligible
    rows = rerank(QUERY, shortlist("employee"), load_chunks())
    assert rows[0]["chunk_id"] == "wifi-staff"
    assert "wifi-visitor-log" != rows[0]["chunk_id"]


def test_top_cutoff_can_hide_a_later_candidate():
    rows = shortlist("contractor", top=2)
    assert "wifi-visitor" not in [row["chunk_id"] for row in rows]
    reranked = rerank(QUERY, rows, load_chunks())
    assert "wifi-visitor" not in [row["chunk_id"] for row in reranked]


def test_unknown_role_is_rejected():
    try:
        allowed_for_role(load_chunks(), "guest")
    except ValueError as exc:
        assert "unknown role" in str(exc)
    else:
        raise AssertionError("unknown role should fail")
