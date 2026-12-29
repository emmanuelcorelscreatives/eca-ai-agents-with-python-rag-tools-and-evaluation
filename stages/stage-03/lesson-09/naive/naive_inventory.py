"""Failure-first inventory: every file is treated as current and visible to employees."""

from pathlib import Path

CORPUS = Path("corpus")


def main() -> None:
    files = sorted(CORPUS.glob("*.md"))
    print(f"files: {len(files)}")
    for path in files:
        print(f"NAIVE INCLUDE {path.name}: status=current access=employee")
    print("NAIVE RESULT: every document is treated as current and employee-visible")


if __name__ == "__main__":
    main()
