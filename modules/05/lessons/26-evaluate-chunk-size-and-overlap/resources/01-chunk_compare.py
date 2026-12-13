AI Agents with Python: RAG, Tools and Evaluation — Lesson 26: Evaluate Chunk Size and Overlap
Resource: chunk_compare.py
Purpose: Runnable, standard-library-only comparison of word-based chunk size and overlap using three representative questions.

DOCUMENT = (
    "For password resets, first verify the requester identity with a staff badge "
    "and a manager callback before sending a reset link. "
    "If either check fails, do not send the reset link. "
    "Record the failed check in the ticket. "
    "For laptop replacements, record the asset tag and the damage description "
    "before preparing a replacement request."
)

CASES = (
    (
        "What must happen before a password reset link is sent?",
        "staff badge and a manager callback before sending a reset link",
    ),
    (
        "What do I record when a verification check fails?",
        "Record the failed check in the ticket",
    ),
    (
        "What details belong in a laptop replacement request?",
        "asset tag and the damage description",
    ),
)

SETTINGS = ((14, 0), (14, 6), (24, 0), (24, 6))


def split_words(text, size, overlap):
    if not (size > 0 and 0 <= overlap < size):
        raise ValueError("size must be positive and overlap smaller than size")

    words = text.split()
    chunks = []
    for start in range(0, len(words), size - overlap):
        part = words[start : start + size]
        if not part:
            break
        chunks.append(" ".join(part))
        if start + size >= len(words):
            break
    return chunks


for size, overlap in SETTINGS:
    chunks = split_words(DOCUMENT, size, overlap)
    stored_words = sum(len(chunk.split()) for chunk in chunks)
    print(f"\nsize={size} overlap={overlap} chunks={len(chunks)} stored_words={stored_words}")

    for question, evidence in CASES:
        matches = [
            number
            for number, chunk in enumerate(chunks, start=1)
            if evidence.lower() in chunk.lower()
        ]
        print(f"  {question} -> {matches if matches else 'SPLIT'}")

    if size == 14:
        print(f"  first two chunks: {chunks[0]!r} | {chunks[1]!r}")


Verified course plan date: 2026-10-23