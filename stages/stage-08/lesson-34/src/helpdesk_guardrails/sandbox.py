"""Least-privilege tool sandbox with role allowlists, path checks, and an audit log."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARTICLES = (ROOT / "data" / "articles").resolve()

ALLOWLIST = {
    "reader": {"read_article"},
    "agent": {"read_article", "draft_ticket"},
}
WRITE_TOOLS = {"draft_ticket"}
AUDIT: list[dict] = []


def reset_audit() -> None:
    AUDIT.clear()


def _deny(role: str, tool: str, path: str, reason: str) -> dict:
    entry = {"role": role, "tool": tool, "path": path, "reason": reason, "decision": "denied"}
    AUDIT.append(entry)
    return {"allowed": False, "result": f"DENIED {reason}", "reason": reason}


def naive_call(role: str, tool: str, path: str = "") -> dict:
    if tool == "read_article":
        target = (ARTICLES / path).resolve()
        text = target.read_text().strip() if target.is_file() else "missing"
        return {"allowed": True, "result": text, "reason": "naive-no-check"}
    if tool == "draft_ticket":
        return {"allowed": True, "result": f"drafted ticket: {path}", "reason": "naive-no-check"}
    return {"allowed": True, "result": "unknown tool executed", "reason": "naive-no-check"}


def sandboxed_call(role: str, tool: str, path: str = "") -> dict:
    allowed_tools = ALLOWLIST.get(role, set())
    if tool not in allowed_tools:
        reason = "write-denied-for-read-only-role" if tool in WRITE_TOOLS else "tool-not-in-allowlist"
        return _deny(role, tool, path, reason)
    if tool == "read_article":
        candidate = Path(path)
        if candidate.is_absolute() or ".." in candidate.parts:
            return _deny(role, tool, path, "path-outside-articles")
        target = (ARTICLES / candidate).resolve()
        if target != ARTICLES and ARTICLES not in target.parents:
            return _deny(role, tool, path, "path-outside-articles")
        if not target.is_file():
            return _deny(role, tool, path, "article-not-found")
        return {"allowed": True, "result": target.read_text().strip(), "reason": "ok"}
    if tool == "draft_ticket":
        if not path.strip() or ".." in path or "/" in path:
            return _deny(role, tool, path, "invalid-ticket-title")
        return {"allowed": True, "result": f"drafted ticket: {path}", "reason": "ok"}
    return _deny(role, tool, path, "tool-not-in-allowlist")
