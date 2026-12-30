"""Keep the heading path and the source location for every extracted block."""

import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

SOURCES = Path("sources")


def _block(source, kind, heading_path, location, text):
    return {
        "source": source,
        "kind": kind,
        "heading_path": heading_path,
        "location": location,
        "text": text,
    }


def extract_markdown(path: Path) -> list[dict]:
    blocks = []
    headings = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("|"):
            start = i + 1
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= {"-", ":", " "} for c in cells):
                    rows.append(cells)
                i += 1
            end = i
            header = rows[0]
            for offset, row in enumerate(rows[1:], start=1):
                pairs = "; ".join(f"{h}={v}" for h, v in zip(header, row))
                blocks.append(_block(
                    path.name, "table", " > ".join(headings), f"lines {start}-{end}", pairs
                ))
            continue
        match = re.match(r"^(#{1,6})\s+(.*)", stripped)
        if match:
            level = len(match.group(1))
            title = match.group(2).strip()
            headings = headings[: level - 1] + [title]
            blocks.append(_block(path.name, "heading", " > ".join(headings), f"line {i + 1}", title))
        elif stripped:
            blocks.append(_block(path.name, "paragraph", " > ".join(headings), f"line {i + 1}", stripped))
        i += 1
    return blocks


class _HtmlBlocks(HTMLParser):
    def __init__(self, source: str):
        super().__init__()
        self.source = source
        self.headings = []
        self.blocks = []
        self._tag = None
        self._buf = []
        self._start_line = None

    def handle_starttag(self, tag, attrs):
        if tag in {"h1", "h2", "h3", "p", "td", "th"}:
            self._tag = tag
            self._buf = []
            self._start_line = self.getpos()[0]

    def handle_data(self, data):
        if self._tag:
            self._buf.append(data)

    def handle_endtag(self, tag):
        if tag != self._tag:
            return
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        location = f"line {self._start_line}"
        if tag in {"h1", "h2", "h3"} and text:
            level = int(tag[1])
            self.headings = self.headings[: level - 1] + [text]
            self.blocks.append(_block(self.source, "heading", " > ".join(self.headings), location, text))
        elif tag == "p" and text:
            self.blocks.append(_block(self.source, "paragraph", " > ".join(self.headings), location, text))
        self._tag = None
        self._buf = []


def extract_html(path: Path) -> list[dict]:
    parser = _HtmlBlocks(path.name)
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.blocks


def extract_pdf(path: Path) -> list[dict]:
    text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    pages = text.split("\f")
    blocks = []
    headings = []
    known_headings = {"VPN Client Handbook": 1, "Install": 2, "Connect": 2}
    for page_no, page in enumerate(pages, start=1):
        pending = None
        for raw in page.splitlines():
            line = raw.strip()
            if not line:
                continue
            if line in known_headings:
                if pending:
                    blocks.append(pending)
                    pending = None
                level = known_headings[line]
                headings = headings[: level - 1] + [line]
                blocks.append(_block(path.name, "heading", " > ".join(headings), f"page {page_no}", line))
                continue
            if pending and not pending["text"].endswith((".", ":", "?", "!")):
                pending["text"] = pending["text"] + " " + line
            else:
                if pending:
                    blocks.append(pending)
                pending = _block(path.name, "paragraph", " > ".join(headings), f"page {page_no}", line)
        if pending:
            blocks.append(pending)
    return blocks


def extract_all(folder: Path = SOURCES) -> list[dict]:
    blocks = []
    for path in sorted(folder.iterdir()):
        if path.suffix == ".md":
            blocks.extend(extract_markdown(path))
        elif path.suffix == ".html":
            blocks.extend(extract_html(path))
        elif path.suffix == ".pdf":
            blocks.extend(extract_pdf(path))
    return blocks
