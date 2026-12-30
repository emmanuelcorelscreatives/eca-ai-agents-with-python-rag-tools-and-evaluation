from rewrite.access import allowed_for_role, denied_for_role
from rewrite.bm25 import load_chunks
from rewrite.cross_encoder import rerank
from rewrite.diagnose import diagnose
from rewrite.rewrite import EXPECTED, ORIGINAL, multi_query, retrieve, rewrite_query


def test_original_query_misses_the_loaner_rule():
    _chunks, _eligible, boosted = retrieve(ORIGINAL, "contractor")
    ids = [row["chunk_id"] for row in boosted]
    assert EXPECTED not in ids
    assert ids[0] == "laptop-request-log"


def test_reranker_cannot_recover_the_missing_chunk():
    chunks = load_chunks()
    _c, _e, boosted = retrieve(ORIGINAL, "contractor")
    reranked = rerank(ORIGINAL, boosted[:5], chunks)
    assert EXPECTED not in [row["chunk_id"] for row in reranked]


def test_rewrite_maps_spare_computer_to_loaner_laptop():
    rewritten, applied = rewrite_query(ORIGINAL)
    assert rewritten == "Can a temporary worker receive a loaner laptop?"
    assert applied == [
        "spare computer -> loaner laptop",
        "contractor -> temporary worker",
        "borrow -> receive",
    ]


def test_rewritten_query_retrieves_the_loaner_rule_first():
    rewritten, _applied = rewrite_query(ORIGINAL)
    _chunks, _eligible, boosted = retrieve(rewritten, "contractor")
    assert boosted[0]["chunk_id"] == EXPECTED


def test_multi_query_fusion_puts_the_loaner_rule_first():
    _runs, fused = multi_query("contractor")
    assert fused[0]["chunk_id"] == EXPECTED
    assert "laptop-request-log" in [row["chunk_id"] for row in fused]


def test_diagnosis_names_vocabulary_mismatch():
    report = diagnose("contractor")
    assert report["in_corpus"] is True
    assert report["eligible"] is True
    assert report["shared"] == []
    assert report["retrieved"] is False
    assert report["cause"] == "vocabulary mismatch"
    assert report["rewrite_rank"] == 1


def test_contractor_cannot_read_admin_stock_but_that_is_not_the_miss():
    denied = {chunk["chunk_id"] for chunk in denied_for_role(load_chunks(), "contractor")}
    assert "laptop-admin-stock" in denied
    eligible = {chunk["chunk_id"] for chunk in allowed_for_role(load_chunks(), "contractor")}
    assert EXPECTED in eligible
    report = diagnose("contractor")
    assert report["cause"] == "vocabulary mismatch"


def test_unknown_role_is_rejected():
    try:
        allowed_for_role(load_chunks(), "guest")
    except ValueError as exc:
        assert "unknown role" in str(exc)
    else:
        raise AssertionError("unknown role should fail")
