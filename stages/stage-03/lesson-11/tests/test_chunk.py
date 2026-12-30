from pathlib import Path

from doc_chunk.chunk import chunk_all, rule_is_whole

SOURCES = Path(__file__).resolve().parents[1] / "sources"
SPLIT = "Split tunneling is disabled for every VPN connection."


def test_four_sources_are_present():
    names = sorted(p.name for p in SOURCES.iterdir())
    assert names == [
        "printer-queue.md",
        "vpn-client-handbook.pdf",
        "vpn-policy.md",
        "wifi-guide.html",
    ]


def test_twelve_content_chunks():
    assert len(chunk_all(SOURCES)) == 12


def test_split_tunneling_rule_stays_whole():
    chunks = chunk_all(SOURCES)
    assert rule_is_whole(chunks, SPLIT)


def test_split_tunneling_keeps_heading_and_line():
    chunk = next(c for c in chunk_all(SOURCES) if c["text"] == SPLIT)
    assert chunk["heading_path"] == "VPN Policy 2027 > Split Tunneling"
    assert chunk["location"] == "line 7"
    assert chunk["source"] == "vpn-policy.md"


def test_context_is_prepended():
    chunk = next(c for c in chunk_all(SOURCES) if c["text"] == SPLIT)
    assert chunk["contextual_text"].startswith(chunk["context"])
    assert "VPN Policy 2027 > Split Tunneling" in chunk["context"]
    assert chunk["text"] in chunk["contextual_text"]


def test_pdf_connect_rule_keeps_page_two():
    chunk = next(c for c in chunk_all(SOURCES) if "multi-factor prompt." in c["text"])
    assert chunk["location"] == "page 2"
    assert "Connect" in chunk["heading_path"]
    assert chunk["text"].endswith("multi-factor prompt.")


def test_html_guest_network_keeps_heading_and_line():
    chunk = next(c for c in chunk_all(SOURCES) if "guest network is for visitors" in c["text"])
    assert chunk["heading_path"] == "WiFi Guide 2027 > Guest Network"
    assert chunk["location"] == "line 9"


def test_table_rows_stay_whole_with_columns():
    rows = [c for c in chunk_all(SOURCES) if c["kind"] == "table"]
    assert len(rows) == 2
    assert all(c["location"] == "lines 7-10" for c in rows)
    assert any("Symptom=Queued job; Action=Cancel that job" == c["text"] for c in rows)


def test_headings_are_not_separate_chunks():
    assert all(c["kind"] != "heading" for c in chunk_all(SOURCES))


def test_every_chunk_has_context():
    for chunk in chunk_all(SOURCES):
        assert chunk["heading_path"]
        assert chunk["location"]
        assert chunk["source"]
        assert chunk["context"].startswith(chunk["source"])
