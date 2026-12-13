AI Agents with Python: RAG, Tools and Evaluation — Lesson 60: Milestone 8: Document Security Regression Cases
Resource: security_gate.py
Purpose: Final corrected, standalone retrieval-guard example for the SEC-02 regression test; the lesson shows the preceding faulty line before applying this correction.

def get_allowed_chunks(request, chunks, server_scopes):
    """Return chunks authorized by scopes supplied by the server.

    The request is accepted to preserve the demonstrated call shape, but its
    self-declared scope must not affect authorization.
    """
    return [chunk for chunk in chunks if chunk['scope'] in server_scopes]


Verified course plan date: 2026-10-23