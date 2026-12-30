"""Ticket drafts. A draft is stored, but it is not submitted."""

DRAFTS: list[dict] = []
IDEMPOTENCY_STORE: dict[str, dict] = {}


def reset_drafts() -> None:
    DRAFTS.clear()
    IDEMPOTENCY_STORE.clear()


def draft_ticket(summary: str, idempotency_key: str) -> dict:
    if idempotency_key in IDEMPOTENCY_STORE:
        stored = IDEMPOTENCY_STORE[idempotency_key]
        if stored["summary"] != summary:
            return {
                "status": "rejected",
                "message": f"idempotency key {idempotency_key} was already used with a different summary",
                "drafts": len(DRAFTS),
            }
        return {
            "status": "replayed",
            "message": stored["message"],
            "drafts": len(DRAFTS),
        }
    draft_id = f"D-{3001 + len(DRAFTS)}"
    DRAFTS.append({"draft_id": draft_id, "summary": summary, "submitted": False})
    message = f"Drafted ticket {draft_id}: {summary}"
    IDEMPOTENCY_STORE[idempotency_key] = {"summary": summary, "message": message}
    return {"status": "drafted", "message": message, "drafts": len(DRAFTS)}
