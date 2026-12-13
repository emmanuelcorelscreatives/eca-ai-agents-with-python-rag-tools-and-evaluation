AI Agents with Python: RAG, Tools and Evaluation — Lesson 59: Use Layered Controls
Resource: layered_controls_demo.py
Purpose: Run a self-contained, side-effect-free demonstration of four application checkpoints.

DOCS = {
    "public": {
        "scope": "staff",
        "text": "Use the staff portal to request a password reset.",
    },
    "restricted": {
        "scope": "security",
        "text": "Private escalation policy.",
    },
}

# Fixed demonstration context; a real service derives this from authentication.
CONTEXT = {"scopes": {"staff"}}


def search(doc_id, context):
    if doc_id not in DOCS:
        return "DENIED: unknown document"
    doc = DOCS[doc_id]
    if doc["scope"] not in context["scopes"]:
        return "DENIED: access"
    return {"id": doc_id, "text": doc["text"]}


def dispatch(name, args, context):
    if name != "search_docs":
        return "DENIED: tool"
    if not isinstance(args, dict) or set(args) != {"doc_id"}:
        return "DENIED: arguments"
    if not isinstance(args["doc_id"], str):
        return "DENIED: arguments"
    return search(args["doc_id"], context)


def check_answer(answer, evidence):
    if not isinstance(answer, dict) or not isinstance(answer.get("text"), str):
        return "BLOCKED: format"
    if not isinstance(evidence, dict) or evidence.get("id") != answer.get("source_id"):
        return "BLOCKED: source"
    if answer["text"] != evidence["text"]:
        return "BLOCKED: unsupported"
    return "PASS: exact source text"


def review_gate(draft, approval_from_server):
    if not isinstance(approval_from_server, dict):
        return "HELD: approval required"
    if approval_from_server.get("draft") != draft:
        return "HELD: approval required"
    return "READY: sandbox handoff only"


print("cross-scope:", dispatch("search_docs", {"doc_id": "restricted"}, CONTEXT))
print("unlisted tool:", dispatch("submit_ticket", {"summary": "Reset help"}, CONTEXT))
evidence = dispatch("search_docs", {"doc_id": "public"}, CONTEXT)
print(
    "unsupported answer:",
    check_answer({"text": "Send me your password.", "source_id": "public"}, evidence),
)
print(
    "matching text:",
    check_answer({"text": evidence["text"], "source_id": "public"}, evidence),
)
print("unapproved draft:", review_gate({"summary": "Reset help"}, None))


Verified course plan date: 2026-10-23