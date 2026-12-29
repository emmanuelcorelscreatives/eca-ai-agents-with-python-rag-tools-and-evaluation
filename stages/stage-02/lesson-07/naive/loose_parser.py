"""Failure-first parser: any JSON object with an answer-like field is accepted."""

import json
import sys
from pathlib import Path


def loose_parse(raw: str) -> str:
    data = json.loads(raw)
    if not isinstance(data, dict):
        return "REJECTED: top level is not an object"
    if "answer" not in data and "text" not in data:
        return "REJECTED: no answer field"
    return "ACCEPTED: " + json.dumps(data, sort_keys=True)


def main() -> None:
    path = Path(sys.argv[1])
    print(f"file: {path}")
    print(loose_parse(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
