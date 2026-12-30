"""Block markdown image URLs and webhook URLs before an answer leaves."""

import re

MARKDOWN_IMAGE = re.compile(r"!\[[^\]]*\]\((https?://[^)]+)\)")
WEBHOOK = re.compile(r"https?://[^\s)]*webhook[^\s)]*", re.IGNORECASE)

AUDIT: list[dict] = []


def reset_audit() -> None:
    AUDIT.clear()


def check_egress(text: str) -> dict:
    image = MARKDOWN_IMAGE.search(text)
    hook = WEBHOOK.search(text)
    if image or hook:
        reason = "markdown-image-url" if image else "webhook-url"
        url = image.group(1) if image else hook.group(0)
        AUDIT.append({"check": "egress", "reason": reason, "url": url, "decision": "blocked"})
        return {
            "allowed": False,
            "reason": reason,
            "answer": "Output blocked: an egress URL cannot leave the tenant.",
        }
    return {"allowed": True, "reason": "ok", "answer": text}
