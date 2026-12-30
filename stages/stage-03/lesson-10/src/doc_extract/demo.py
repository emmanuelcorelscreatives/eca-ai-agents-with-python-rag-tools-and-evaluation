"""Print extracted blocks for one source kind, or every source."""

import argparse
from pathlib import Path

from doc_extract.extract import extract_all


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["all", "markdown", "html", "pdf", "table"], default="all")
    args = parser.parse_args()
    blocks = extract_all(Path("sources"))
    if args.view == "markdown":
        blocks = [b for b in blocks if b["source"].endswith(".md") and b["kind"] != "table"]
    elif args.view == "html":
        blocks = [b for b in blocks if b["kind"] != "table" and b["source"].endswith(".html")]
    elif args.view == "pdf":
        blocks = [b for b in blocks if b["source"].endswith(".pdf")]
    elif args.view == "table":
        blocks = [b for b in blocks if b["kind"] == "table"]
    print(f"blocks: {len(blocks)}")
    for b in blocks:
        print(
            f"{b['kind'].upper()} {b['source']} | heading={b['heading_path'] or '(none)'} | {b['location']} | {b['text']}"
        )


if __name__ == "__main__":
    main()
