from pathlib import Path

from doc_extract.extract import extract_all, extract_html, extract_markdown, extract_pdf

SOURCES = Path("sources")


def test_four_sources_are_present():
    names = sorted(p.name for p in SOURCES.iterdir() if p.suffix in {".md", ".html", ".pdf"})
    assert names == [
        "printer-queue.md",
        "vpn-client-handbook.pdf",
        "vpn-policy.md",
        "wifi-guide.html",
    ]


def test_markdown_keeps_heading_path_and_line():
    blocks = extract_markdown(SOURCES / "vpn-policy.md")
    split = next(b for b in blocks if b["text"] == "Split tunneling is disabled for every VPN connection.")
    assert split["heading_path"] == "VPN Policy 2027 > Split Tunneling"
    assert split["location"] == "line 7"


def test_markdown_mfa_heading_path():
    blocks = extract_markdown(SOURCES / "vpn-policy.md")
    mfa = next(b for b in blocks if b["text"].startswith("Multi-factor authentication is required"))
    assert mfa["heading_path"] == "VPN Policy 2027 > Multi-Factor Authentication"
    assert mfa["location"] == "line 11"


def test_html_keeps_heading_path_and_line():
    blocks = extract_html(SOURCES / "wifi-guide.html")
    guest = next(b for b in blocks if b["text"].startswith("The guest network"))
    assert guest["heading_path"] == "WiFi Guide 2027 > Guest Network"
    assert guest["location"] == "line 9"


def test_pdf_keeps_page_and_heading_path():
    blocks = extract_pdf(SOURCES / "vpn-client-handbook.pdf")
    connect = next(b for b in blocks if b["text"].startswith("Open the client"))
    assert connect["heading_path"] == "VPN Client Handbook > Connect"
    assert connect["location"] == "page 2"
    assert connect["text"].endswith("multi-factor prompt.")


def test_pdf_page_one_install_section():
    blocks = extract_pdf(SOURCES / "vpn-client-handbook.pdf")
    install = next(b for b in blocks if b["text"].startswith("Download the signed client"))
    assert install["heading_path"] == "VPN Client Handbook > Install"
    assert install["location"] == "page 1"


def test_table_rows_keep_columns_and_heading():
    blocks = [b for b in extract_markdown(SOURCES / "printer-queue.md") if b["kind"] == "table"]
    assert len(blocks) == 2
    assert blocks[0]["text"] == "Symptom=Queued job; Action=Cancel that job"
    assert blocks[1]["text"] == "Symptom=Stuck spooler; Action=Restart the print spooler"
    assert all(b["heading_path"] == "Printer Queue Guide > Queue Actions" for b in blocks)
    assert all(b["location"] == "lines 7-10" for b in blocks)


def test_every_block_has_heading_and_location():
    blocks = extract_all(SOURCES)
    assert blocks
    assert all(b["heading_path"] for b in blocks)
    assert all(b["location"] for b in blocks)


def test_all_view_has_twenty_three_blocks():
    assert len(extract_all(SOURCES)) == 23


def test_sources_name_the_file():
    blocks = extract_all(SOURCES)
    assert {b["source"] for b in blocks} == {
        "printer-queue.md",
        "vpn-client-handbook.pdf",
        "vpn-policy.md",
        "wifi-guide.html",
    }
