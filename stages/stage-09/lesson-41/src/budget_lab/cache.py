"""A local prompt cache keyed by the shared prompt prefix."""

from __future__ import annotations

import hashlib


class PromptCache:
    def __init__(self) -> None:
        self._store: dict[str, str] = {}

    def key_for(self, prefix: str) -> str:
        return hashlib.sha256(prefix.encode("utf-8")).hexdigest()

    def lookup(self, prefix: str) -> bool:
        return self.key_for(prefix) in self._store

    def store(self, prefix: str) -> str:
        key = self.key_for(prefix)
        self._store[key] = prefix
        return key
