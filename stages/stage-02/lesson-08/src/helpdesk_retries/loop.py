"""Classify each reply, retry only recoverable failures, and check content after the schema."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import ValidationError

from helpdesk_retries.models import Answer

SOURCES = Path("sources")
MAX_ATTEMPTS = 3


@dataclass
class Outcome:
    status: str
    attempts: int
    detail: str
    log: list[str] = field(default_factory=list)


def load_sources() -> dict[str, str]:
    return {path.stem: path.read_text(encoding="utf-8") for path in sorted(SOURCES.glob("*.txt"))}


def content_errors(answer: Answer, sources: dict[str, str]) -> list[str]:
    errors: list[str] = []
    if answer.abstained:
        return errors
    for cite in answer.citations:
        source = sources.get(cite.source_id)
        if source is None:
            errors.append(f"unknown source_id {cite.source_id}")
            continue
        if cite.end > len(source):
            errors.append(f"{cite.source_id} span [{cite.start}:{cite.end}] is past the end of the source")
            continue
        span = source[cite.start:cite.end]
        if span != cite.quote:
            errors.append(
                f"{cite.source_id} span [{cite.start}:{cite.end}] does not match the quote"
            )
        elif cite.quote not in source:
            errors.append(f"quote is not in {cite.source_id}")
    return errors


def schema_errors(exc: ValidationError) -> str:
    parts = []
    for err in exc.errors():
        loc = ".".join(str(part) for part in err["loc"]) or "(model)"
        parts.append(f"{loc}: {err['msg']}")
    return "; ".join(parts)


def run_loop(replies: list[dict], max_attempts: int = MAX_ATTEMPTS) -> Outcome:
    sources = load_sources()
    log: list[str] = []
    used = 0
    for reply in replies:
        if used >= max_attempts:
            break
        used += 1
        reason = reply.get("finish_reason", "stop")
        content = reply.get("content", "")
        log.append(f"attempt {used}: finish_reason={reason}")

        if reason == "refusal":
            log.append("  REFUSED: the model declined, so this is not retried as bad JSON")
            return Outcome("refused", used, "model refusal", log)

        if reason == "length":
            log.append("  TRUNCATED: finish_reason is length, JSON is incomplete")
            if used >= max_attempts:
                break
            log.append("  retry: ask again for one complete JSON object")
            continue

        try:
            json.loads(content)
        except json.JSONDecodeError as exc:
            log.append(f"  INVALID JSON: {exc.msg}")
            if used >= max_attempts:
                break
            log.append("  retry: send the parse error back")
            continue

        try:
            answer = Answer.model_validate_json(content)
        except ValidationError as exc:
            log.append(f"  VALIDATION FAILED: {schema_errors(exc)}")
            if used >= max_attempts:
                break
            log.append("  retry: send the validation errors back")
            continue

        problems = content_errors(answer, sources)
        if problems:
            log.append("  SCHEMA PASSED, CONTENT REJECTED")
            for problem in problems:
                log.append(f"  {problem}")
            if used >= max_attempts:
                break
            log.append("  retry: the JSON is valid, but the citation is not true")
            continue

        log.append("  ACCEPTED: schema passed and citation matches the source")
        log.append(f"  text: {answer.text}")
        if answer.citations:
            cite = answer.citations[0]
            log.append(f"  citation: {cite.source_id} [{cite.start}:{cite.end}]")
        return Outcome("accepted", used, "schema and content passed", log)

    if used < max_attempts:
        log.append(f"GAVE UP: no further reply after {used} attempt(s), bounded at {max_attempts}")
    else:
        log.append(f"GAVE UP: {used} attempt(s), bounded at {max_attempts}")
    return Outcome("gave_up", used, "stopped without an accepted answer", log)
