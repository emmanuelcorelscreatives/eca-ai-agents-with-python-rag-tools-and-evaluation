AI Agents with Python: RAG, Tools and Evaluation — Lesson 32: Apply Trusted Access Filters
Resource: access_filter_demo.py
Purpose: Runnable, synthetic Chroma example and access-boundary assertions. Use the course environment with Chroma installed; run `python access_filter_demo.py`.

from dataclasses import dataclass
import chromadb


class AccessDenied(Exception):
    pass


@dataclass(frozen=True)
class Principal:
    user_id: str


# Application-owned directory for this local demonstration.
SCOPES = {
    "staff-17": frozenset({"public"}),
    "it-04": frozenset({"public", "it"}),
}

# Synthetic corpus manifest. Titles and text are not stored in the vector index.
MANIFEST = {
    "public-1": {
        "scope": "public",
        "title": "Password reset basics",
        "text": "Use the approved self-service password reset page.",
        "vector": [0.7, 0.3],
    },
    "it-1": {
        "scope": "it",
        "title": "IT reset procedure",
        "text": "IT staff verify the caller before a manual reset.",
        "vector": [0.9, 0.1],
    },
    "finance-1": {
        "scope": "finance",
        "title": "Restricted finance reset procedure",
        "text": "SYNTHETIC_FINANCE_MARKER: finance-only test passage.",
        "vector": [1.0, 0.0],
    },
}


def make_collection():
    collection = chromadb.Client().create_collection(name="helpdesk_access_demo")
    collection.add(
        ids=list(MANIFEST),
        embeddings=[record["vector"] for record in MANIFEST.values()],
        metadatas=[{"scope": record["scope"]} for record in MANIFEST.values()],
    )
    return collection


def allowed_scopes(principal: Principal) -> frozenset[str]:
    return SCOPES.get(principal.user_id, frozenset())


def search(collection, principal: Principal, query_embedding: list[float]):
    allowed = allowed_scopes(principal)
    if not allowed:
        raise AccessDenied("Access denied")

    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=2,
        where={"scope": {"$in": sorted(allowed)}},
        include=["metadatas"],
    )
    ids = result["ids"][0]
    metadatas = result["metadatas"][0]
    if len(ids) != len(metadatas):
        raise AccessDenied("Access denied")

    checked = []
    for chunk_id, metadata in zip(ids, metadatas):
        record = MANIFEST.get(chunk_id)
        if (
            record is None
            or not isinstance(metadata, dict)
            or record["scope"] not in allowed
            or metadata.get("scope") != record["scope"]
        ):
            raise AccessDenied("Access denied")
        checked.append(chunk_id)

    # Read protected titles and text only after every candidate passes.
    return [
        {"id": chunk_id,
         "title": MANIFEST[chunk_id]["title"],
         "text": MANIFEST[chunk_id]["text"]}
        for chunk_id in checked
    ]


def must_deny(action):
    try:
        action()
    except AccessDenied:
        return
    raise AssertionError("Expected access denial")


def main():
    collection = make_collection()
    vector = [1.0, 0.0]  # Fixed demonstration vector, not a text embedding.
    staff = Principal("staff-17")  # Constructed by this application's test harness.
    it_staff = Principal("it-04")

    staff_results = search(collection, staff, vector)
    assert {item["id"] for item in staff_results} == {"public-1"}
    assert "Restricted finance reset procedure" not in str(staff_results)
    assert "SYNTHETIC_FINANCE_MARKER" not in str(staff_results)

    it_results = search(collection, it_staff, vector)
    assert {item["id"] for item in it_results} == {"public-1", "it-1"}

    request_body = {"question": "How do I reset a password?", "scope": "finance"}
    assert request_body["scope"] == "finance"
    assert {item["id"] for item in search(collection, staff, vector)} == {"public-1"}

    must_deny(lambda: search(collection, Principal("unknown"), vector))

    class FaultyIndex:
        def query(self, **kwargs):
            assert kwargs["where"] == {"scope": {"$in": ["public"]}}
            return {
                "ids": [["finance-1"]],
                "metadatas": [[{"scope": "finance"}]],
            }

    must_deny(lambda: search(FaultyIndex(), staff, vector))
    print("access checks passed")


if __name__ == "__main__":
    main()


Verified course plan date: 2026-10-23