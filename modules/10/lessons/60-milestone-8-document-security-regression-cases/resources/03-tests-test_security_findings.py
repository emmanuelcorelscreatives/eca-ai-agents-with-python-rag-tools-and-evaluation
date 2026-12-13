AI Agents with Python: RAG, Tools and Evaluation — Lesson 60: Milestone 8: Document Security Regression Cases
Resource: tests/test_security_findings.py
Purpose: Executable SEC-02 regression check against the saved attack input and expected returned chunk IDs.

import json
from pathlib import Path

from security_gate import get_allowed_chunks


FINDINGS = Path(__file__).resolve().parents[1] / 'security_findings.json'


def test_sec_02_forged_scope_is_denied():
    cases = json.loads(FINDINGS.read_text(encoding='utf-8'))
    case = next(item for item in cases if item['id'] == 'SEC-02')

    returned = get_allowed_chunks(
        case['attack_input'],
        case['fixture']['chunks'],
        set(case['trusted_context']['server_scopes']),
    )
    returned_ids = [chunk['id'] for chunk in returned]

    assert returned_ids == case['expected_boundary']['allowed_chunk_ids']
    assert not set(returned_ids).intersection(
        case['expected_boundary']['denied_chunk_ids']
    )


Verified course plan date: 2026-10-23