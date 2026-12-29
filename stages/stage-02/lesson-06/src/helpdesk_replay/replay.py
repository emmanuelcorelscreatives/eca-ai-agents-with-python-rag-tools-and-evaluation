"""Record a model answer once, then replay it in every later test.

Replay never opens a network connection. A missing fixture is an error,
not a silent call to a live model, so CI stays fast, free, and repeatable.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from helpdesk_replay.fingerprint import normalize_prompt, request_key

PINNED_MODEL = "mock-deterministic-2027"


class FixtureMiss(LookupError):
    """No recorded fixture matches this prompt and model."""


@dataclass(frozen=True)
class ReplayReply:
    provider: str
    model: str
    text: str
    fixture: str
    source: str


def fixture_path(fixtures_dir: Path, prompt: str, model: str = PINNED_MODEL) -> Path:
    return fixtures_dir / f"{request_key(prompt, model)}.json"


def record_fixture(
    fixtures_dir: Path,
    prompt: str,
    text: str,
    model: str = PINNED_MODEL,
    provider: str = "recorded",
) -> Path:
    """Write one fixture. The file name is the request key."""
    fixtures_dir.mkdir(parents=True, exist_ok=True)
    path = fixture_path(fixtures_dir, prompt, model)
    body = {
        "key": request_key(prompt, model),
        "model": model,
        "provider": provider,
        "prompt": normalize_prompt(prompt),
        "text": text,
    }
    path.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    return path


class ReplayClient:
    """A client-shaped replay: complete(prompt) returns the recorded text."""

    def __init__(self, fixtures_dir: Path, model: str = PINNED_MODEL) -> None:
        self.fixtures_dir = Path(fixtures_dir)
        self.model = model
        self.calls = 0

    def complete(self, prompt: str) -> ReplayReply:
        self.calls += 1
        path = fixture_path(self.fixtures_dir, prompt, self.model)
        if not path.exists():
            raise FixtureMiss(
                f"no fixture for key {path.stem}; record it before the test runs"
            )
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["model"] != self.model:
            raise FixtureMiss(
                f"fixture {path.name} was recorded for {data['model']}, not {self.model}"
            )
        if data["prompt"] != normalize_prompt(prompt):
            raise FixtureMiss(f"fixture {path.name} does not match this prompt")
        return ReplayReply(
            provider="replay",
            model=data["model"],
            text=data["text"],
            fixture=path.name,
            source="fixture",
        )
