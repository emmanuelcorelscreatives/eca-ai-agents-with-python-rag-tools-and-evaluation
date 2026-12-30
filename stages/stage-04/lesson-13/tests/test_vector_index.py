import json
import sqlite3

from vector_index.embed import cosine, embed
from vector_index.index import DB, build_index, search

QUERY = "How can I work from home?"


def test_home_query_matches_vpn_remote():
    assert cosine(embed(QUERY), embed("To connect to the company VPN, use the 2027 VPN client.")) == 1.0


def test_unrelated_chunk_scores_zero():
    printer = "If a print job stays in the queue, cancel that job or restart the print spooler."
    assert cosine(embed(QUERY), embed(printer)) == 0.0


def test_embedding_is_unit_length():
    vector = embed("Split tunneling is disabled on the VPN.")
    assert abs(sum(v * v for v in vector) - 1.0) < 1e-9


def test_empty_text_stays_zero():
    assert embed("") == [0.0] * 6


def test_index_stores_six_vectors():
    assert build_index() == 6
    conn = sqlite3.connect(DB)
    ids = [row[0] for row in conn.execute("SELECT chunk_id FROM vectors ORDER BY chunk_id")]
    conn.close()
    assert ids == ["printer-queue", "vpn-mfa", "vpn-remote", "vpn-split", "wifi-guest", "wifi-staff"]


def test_search_ranks_vpn_remote_first():
    build_index()
    hits = search(QUERY)
    assert hits[0]["chunk_id"] == "vpn-remote"
    assert round(hits[0]["cosine"], 3) == 1.0


def test_search_second_is_split_tunneling():
    build_index()
    hits = search(QUERY)
    assert hits[1]["chunk_id"] == "vpn-split"
    assert round(hits[1]["cosine"], 3) == 0.447


def test_search_is_reproducible():
    build_index()
    first = [(h["chunk_id"], round(h["cosine"], 6)) for h in search(QUERY)]
    build_index()
    second = [(h["chunk_id"], round(h["cosine"], 6)) for h in search(QUERY)]
    assert first == second


def test_stored_embedding_round_trips():
    build_index()
    conn = sqlite3.connect(DB)
    raw = conn.execute("SELECT embedding FROM vectors WHERE chunk_id = 'vpn-remote'").fetchone()[0]
    conn.close()
    assert json.loads(raw) == embed("To connect to the company VPN, use the 2027 VPN client and connect to vpn.examplecorp.com.")


def test_limit_returns_three():
    build_index()
    assert len(search(QUERY, limit=3)) == 3
