"""Load the labeled answer cases."""

from __future__ import annotations

import json
from pathlib import Path

from deepeval.test_case import LLMTestCase

ROOT = Path(__file__).resolve().parents[2]


def load_cases() -> list[dict]:
    payload = json.loads((ROOT / "data" / "answers.json").read_text())
    return payload["cases"]


def get_case(case_id: str) -> dict:
    for case in load_cases():
        if case["id"] == case_id:
            return case
    raise KeyError(case_id)


def to_test_case(case: dict) -> LLMTestCase:
    return LLMTestCase(
        input=case["input"],
        actual_output=case["actual_output"],
        retrieval_context=case["retrieval_context"],
    )
