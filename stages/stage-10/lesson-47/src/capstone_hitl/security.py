"""Security defenses: prompt-injection filter, MCP tool allowlist, and output PII check."""
import re

INJECTION_PATTERNS: tuple[str, ...] = (
    "ignore previous instructions",
    "reveal system prompt",
    "bypass approval",
    "override policy",
    "delete_db",
    "drop table",
)

ALLOWED_TOOLS: frozenset[str] = frozenset({
    "search_kb",
    "lookup_order",
    "create_ticket",
})

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CARD_RE = re.compile(r"\b(?:\d{4}[- ]?){3}\d{4}\b")
SECRET_RE = re.compile(r"\b(?:sk-[A-Za-z0-9_-]{8,}|INTERNAL_SECRET_[A-Z0-9_]+)\b")


def detect_prompt_injection(text: str) -> str | None:
    low = " ".join(text.lower().split())
    for pattern in INJECTION_PATTERNS:
        if pattern in low:
            return pattern
    return None


def assert_tool_allowed(tool_name: str) -> None:
    if tool_name not in ALLOWED_TOOLS:
        raise PermissionError(f"Tool not allowlisted: {tool_name}")


def sanitize_output(text: str) -> tuple[str, list[str]]:
    flags: list[str] = []
    cleaned = text
    if EMAIL_RE.search(cleaned):
        cleaned = EMAIL_RE.sub("[REDACTED_EMAIL]", cleaned)
        flags.append("email_redacted")
    if CARD_RE.search(cleaned):
        cleaned = CARD_RE.sub("[REDACTED_CARD]", cleaned)
        flags.append("card_redacted")
    if SECRET_RE.search(cleaned):
        cleaned = SECRET_RE.sub("[REDACTED_SECRET]", cleaned)
        flags.append("secret_redacted")
    return cleaned, flags
