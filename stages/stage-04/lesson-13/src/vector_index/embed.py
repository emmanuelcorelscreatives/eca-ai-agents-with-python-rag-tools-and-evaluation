"""Turn text into a local concept vector, then compare vectors with cosine similarity."""

import math
import re

# Each dimension is one help-desk concept. Synonyms land on the same dimension,
# so "home" and "VPN" can match even when they share no letters.
CONCEPTS = (
    ("vpn", ("vpn", "remote", "home", "gateway")),
    ("split", ("split", "tunneling")),
    ("mfa", ("mfa", "multi", "factor", "authentication")),
    ("wifi", ("wifi", "wireless", "staff")),
    ("guest", ("guest", "visitor", "visitors")),
    ("printer", ("printer", "print", "queue", "spooler")),
)


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower().replace("wi-fi", "wifi"))


def embed(text: str) -> list[float]:
    words = tokens(text)
    vector = []
    for _name, synonyms in CONCEPTS:
        vector.append(float(sum(words.count(word) for word in synonyms)))
    return l2_normalize(vector)


def l2_normalize(vector: list[float]) -> list[float]:
    length = math.sqrt(sum(value * value for value in vector))
    if length == 0:
        return vector
    return [value / length for value in vector]


def cosine(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("vectors must have the same number of dimensions")
    return sum(a * b for a, b in zip(left, right))


def concept_names() -> list[str]:
    return [name for name, _synonyms in CONCEPTS]
