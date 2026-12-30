"""Print structure-aware chunks, or compare them with the naive windows."""

import argparse
from pathlib import Path

from doc_chunk.chunk import chunk_all


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["all", "policy", "context", "tables"], default="all")
    args = parser.parse_args()
    chunks = chunk_all(Path("sources"))
    if args.view == "policy":
        chunks = [c for c in chunks if c["source"] == "vpn-policy.md"]
    elif args.view == "tables":
        chunks = [c for c in chunks if c["kind"] == "table"]
    print(f"chunks: {len(chunks)}")
    for c in chunks:
        if args.view == "context":
            print(f"{c['id']} CONTEXT: {c['context']}")
            print(f"  TEXT: {c['text']}")
        else:
            print(f"{c['id']} {c['source']} | {c['heading_path']} | {c['location']} | {c['text']}")
    if args.view == "all":
        print("CHUNK RESULT: each rule stays whole, with its heading path and source location")


if __name__ == "__main__":
    main()
