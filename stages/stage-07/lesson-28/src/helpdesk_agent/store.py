"""In-memory write log. A draft is recorded only when the write tool runs."""

WRITES: list[str] = []


def reset_writes() -> None:
    WRITES.clear()


def record_draft(title: str) -> str:
    WRITES.append(title)
    return f"drafted: {title}"
