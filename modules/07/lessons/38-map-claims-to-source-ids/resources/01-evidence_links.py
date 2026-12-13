AI Agents with Python: RAG, Tools and Evaluation — Lesson 38: Map Claims to Source IDs
Resource: evidence_links.py
Purpose: Runnable synthetic example of claim-level source-location lookup.

evidence = {
    "access-v4-s3": {
        "title": "Access Request Guide",
        "version": "4",
        "section": "Request access",
        "location": "/docs/access-guide#request-access",
    },
    "signin-v2-s2": {
        "title": "Sign-In Guide",
        "version": "2",
        "section": "Second sign-in step",
        "location": "/docs/sign-in-guide#second-step",
    },
}

claims = [
    {
        "text": "Request application access through the employee portal.",
        "source_ids": ["access-v4-s3"],
    },
    {
        "text": "Complete a second sign-in step before using the application.",
        "source_ids": ["signin-v2-s2", "access-v4-s3"],
    },
]


def resolve_claims(claims, evidence):
    resolved = []
    for claim in claims:
        references = []
        unresolved_source_ids = []
        for source_id in claim["source_ids"]:
            record = evidence.get(source_id)
            if record is None:
                unresolved_source_ids.append(source_id)
                continue
            references.append({
                "source_id": source_id,
                "title": record["title"],
                "version": record["version"],
                "section": record["section"],
                "location": record["location"],
            })
        resolved.append({
            "text": claim["text"],
            "references": references,
            "unresolved_source_ids": unresolved_source_ids,
        })
    return resolved


for claim in resolve_claims(claims, evidence):
    print(claim["text"])
    for ref in claim["references"]:
        print(
            f'  [{ref["source_id"]}] {ref["title"]} '
            f'v{ref["version"]}, {ref["section"]}: {ref["location"]}'
        )
    if claim["unresolved_source_ids"]:
        print("  Unresolved:", ", ".join(claim["unresolved_source_ids"]))


Verified course plan date: 2026-10-23