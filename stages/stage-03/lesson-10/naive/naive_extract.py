"""Failure-first extraction: flatten every source into plain lines and drop headings and locations."""

import re
import subprocess
from pathlib import Path

SOURCES = Path("sources")


def flatten(text: str) -> list[str]:
    text = re.sub(r"<[^>]+>", " ", text)
    lines = []
    for raw in text.splitlines():
        line = raw.strip().lstrip("#").strip()
        if not line or set(line) <= {"|", "-", ":", " "}:
            continue
        line = line.replace("|", " ")
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            lines.append(line)
    return lines


def main() -> None:
    files = sorted(p for p in SOURCES.iterdir() if p.suffix in {".md", ".html", ".pdf"})
    print(f"files: {len(files)}")
    for path in files:
        if path.suffix == ".pdf":
            text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
        else:
            text = path.read_text(encoding="utf-8")
        lines = flatten(text)
        print(f"NAIVE {path.name}: {len(lines)} lines, headings dropped, source locations dropped")
        for line in lines:
            print(f"  {line}")
    print("NAIVE RESULT: extracted text has no heading path and no source location")


if __name__ == "__main__":
    main()
