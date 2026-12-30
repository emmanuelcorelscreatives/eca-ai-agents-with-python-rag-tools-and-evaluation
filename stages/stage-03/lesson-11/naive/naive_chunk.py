"""Failure-first chunking: join every extracted line, then cut fixed-size windows."""

from pathlib import Path

from doc_chunk.extract import extract_all

WINDOW = 90


def naive_chunks(folder: Path = Path("sources"), window: int = WINDOW) -> list[str]:
    text = " ".join(block["text"] for block in extract_all(folder))
    return [text[i:i + window] for i in range(0, len(text), window)]


def main() -> None:
    chunks = naive_chunks()
    print(f"chunks: {len(chunks)}")
    print(f"window: {WINDOW} characters, headings not attached")
    for i, chunk in enumerate(chunks, start=1):
        print(f"NAIVE CHUNK {i}: {chunk}")
    print("NAIVE RESULT: fixed windows can split a policy and drop the heading")


if __name__ == "__main__":
    main()
