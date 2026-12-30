from hybrid.bm25 import bm25_scores, idf, load_chunks, tokenize
from hybrid.dense import dense_scores
from hybrid.rrf import reciprocal_rank_fusion


def test_tokenizer_splits_hostname():
    assert tokenize("vpn.examplecorp.com") == ["vpn", "examplecorp", "com"]


def test_idf_is_positive_for_common_term():
    assert idf(doc_freq=6, doc_count=6) > 0


def test_bm25_home_paraphrase_scores_zero():
    hits = bm25_scores("How can I work from home?")
    assert all(hit["bm25"] == 0 for hit in hits)


def test_bm25_hostname_ranks_vpn_remote_first():
    hits = bm25_scores("examplecorp.com")
    assert hits[0]["chunk_id"] == "vpn-remote"
    assert hits[0]["bm25"] > hits[1]["bm25"]


def test_dense_home_ranks_vpn_remote_first():
    hits = dense_scores("How can I work from home?", load_chunks())
    assert hits[0]["chunk_id"] == "vpn-remote"
    assert hits[0]["cosine"] == 1.0


def test_dense_hostname_scores_zero():
    hits = dense_scores("examplecorp.com", load_chunks())
    assert all(hit["cosine"] == 0 for hit in hits)


def test_fusion_home_keeps_dense_winner():
    chunks = load_chunks()
    fused = reciprocal_rank_fusion([
        (bm25_scores("How can I work from home?", chunks), "bm25"),
        (dense_scores("How can I work from home?", chunks), "cosine"),
    ])
    assert fused[0]["chunk_id"] == "vpn-remote"
    assert fused[0]["ranks"] == ["cosine:1"]


def test_fusion_hostname_keeps_bm25_winner():
    chunks = load_chunks()
    fused = reciprocal_rank_fusion([
        (bm25_scores("examplecorp.com", chunks), "bm25"),
        (dense_scores("examplecorp.com", chunks), "cosine"),
    ])
    assert fused[0]["chunk_id"] == "vpn-remote"
    assert fused[0]["ranks"] == ["bm25:1"]


def test_fusion_adds_both_lists_when_both_have_evidence():
    chunks = load_chunks()
    query = "printer queue home"
    fused = reciprocal_rank_fusion([
        (bm25_scores(query, chunks), "bm25"),
        (dense_scores(query, chunks), "cosine"),
    ])
    assert fused[0]["chunk_id"] == "printer-queue"
    assert fused[0]["ranks"] == ["bm25:1", "cosine:1"]
    assert "vpn-remote" in [hit["chunk_id"] for hit in fused]


def test_rrf_uses_rank_not_raw_score():
    left = [
        {"chunk_id": "a", "source": "S", "bm25": 100.0},
        {"chunk_id": "b", "source": "S", "bm25": 1.0},
    ]
    right = [
        {"chunk_id": "b", "source": "S", "cosine": 0.9},
        {"chunk_id": "a", "source": "S", "cosine": 0.1},
    ]
    fused = reciprocal_rank_fusion([(left, "bm25"), (right, "cosine")], k=60)
    # a: 1/61 + 1/62, b: 1/62 + 1/61, equal, then chunk id order
    assert abs(fused[0]["rrf"] - fused[1]["rrf"]) < 1e-12
