"""Failure-first manifest: list every file name and treat the listing as the corpus record."""

from pathlib import Path

CORPUS = Path("corpus")


def main() -> None:
    files = sorted(p.name for p in CORPUS.iterdir() if p.suffix == ".md")
    print(f"files: {len(files)}")
    for name in files:
        print(f"NAIVE ENTRY {name}: listed, no hash, no version, no access")
    print("NAIVE RESULT: a file listing cannot prove which version was ingested or who may read it")


if __name__ == "__main__":
    main()
