AI Agents with Python: RAG, Tools and Evaluation — Lesson 46: Authorize Every Tool Operation
Resource: authorization.py
Purpose: Runnable, standard-library example of per-operation document and draft authorization.

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Principal:
    user_id: str


@dataclass
class Store:
    documents: dict[str, str]
    readers: dict[str, set[str]]
    draft_enabled: set[str]
    drafts: list[dict[str, str]] = field(default_factory=list)


def execute(call: dict, principal: Principal | None, store: Store) -> dict:
    # The caller must supply a principal from a trusted server context.
    # Never build it from call or call['arguments'].
    if principal is None or not principal.user_id:
        return {"status": "denied"}

    name = call.get("name")
    args = call.get("arguments")
    if not isinstance(args, dict):
        return {"status": "invalid"}

    if name == "document_search":
        if set(args) != {"query"} or not isinstance(args["query"], str):
            return {"status": "invalid"}
        query = args["query"].strip().casefold()
        if not query:
            return {"status": "invalid"}
        hits = [
            {"id": doc_id, "text": text}
            for doc_id, text in store.documents.items()
            if principal.user_id in store.readers.get(doc_id, set())
            and query in text.casefold()
        ]
        return {"status": "ok", "hits": hits}

    if name == "ticket_draft":
        if set(args) != {"subject", "description"} or any(
            not isinstance(args[key], str) or not args[key].strip()
            for key in ("subject", "description")
        ):
            return {"status": "invalid"}
        if principal.user_id not in store.draft_enabled:
            return {"status": "denied"}
        draft = {
            "owner_id": principal.user_id,
            "subject": args["subject"].strip(),
            "description": args["description"].strip(),
        }
        store.drafts.append(draft)
        return {"status": "ok", "draft": draft.copy()}

    return {"status": "invalid"}


Verified course plan date: 2026-10-23