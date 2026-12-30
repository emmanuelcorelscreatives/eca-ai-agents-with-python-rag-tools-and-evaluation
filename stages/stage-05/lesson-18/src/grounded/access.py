"""Pre-retrieval role filter.

A chunk is eligible only when the caller's role is listed in allowed_roles.
The filter runs before BM25 and before the dense ranking, so a forbidden
chunk is never scored and never occupies a rank.
"""

ROLES = ("employee", "contractor", "admin")


def allowed_for_role(chunks: list[dict], role: str) -> list[dict]:
    if role not in ROLES:
        raise ValueError(f"unknown role: {role}")
    return [chunk for chunk in chunks if role in chunk["allowed_roles"]]


def denied_for_role(chunks: list[dict], role: str) -> list[dict]:
    if role not in ROLES:
        raise ValueError(f"unknown role: {role}")
    return [chunk for chunk in chunks if role not in chunk["allowed_roles"]]
