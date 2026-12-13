AI Agents with Python: RAG, Tools and Evaluation — Lesson 67: Unit-Test Deterministic Components
Resource: tests/test_rules.py
Purpose: Runnable pytest examples with isolated fixtures and exact assertions for all five deterministic rule groups.

import pytest

from rules import (
    can_spend,
    filter_chunks,
    parse_tool_call,
    resolve_citations,
    validate_answer,
)


@pytest.fixture
def chunks():
    return [
        {'id': 'C-PUB', 'scope': 'public', 'location': 'policy.md#public'},
        {'id': 'C-STAFF', 'scope': 'staff', 'location': 'policy.md#staff'},
        {'id': 'C-HR', 'scope': 'hr', 'location': 'private.md#hr'},
    ]


@pytest.fixture
def allowed_scopes():
    return frozenset({'public', 'staff'})


def test_parse_tool_call_accepts_valid_shape():
    proposal = {'name': 'search_documents', 'arguments': {'query': 'reset password'}}
    name, arguments = parse_tool_call(proposal)
    assert name == 'search_documents'
    assert arguments == {'query': 'reset password'}


@pytest.mark.parametrize('proposal', [
    None,
    {'name': 'search_documents'},
    {'name': 4, 'arguments': {}},
    {'name': 'search_documents', 'arguments': []},
])
def test_parse_tool_call_rejects_bad_shape(proposal):
    with pytest.raises(ValueError):
        parse_tool_call(proposal)


def test_validate_answer_accepts_claim():
    answer = {
        'status': 'answered',
        'claims': [{'text': 'Use the staff guide.', 'source_ids': ['C-STAFF']}],
    }
    assert validate_answer(answer) == answer


@pytest.mark.parametrize('answer', [
    {'status': 'unknown', 'claims': []},
    {'status': 'answered', 'claims': [{'text': '', 'source_ids': ['C-PUB']}]},
    {'status': 'answered', 'claims': [{'text': 'A claim', 'source_ids': 'C-PUB'}]},
])
def test_validate_answer_rejects_bad_fields(answer):
    with pytest.raises(ValueError):
        validate_answer(answer)


def test_filter_chunks_keeps_only_allowed_scopes(chunks, allowed_scopes):
    visible = filter_chunks(chunks, allowed_scopes)
    assert [chunk['id'] for chunk in visible] == ['C-PUB', 'C-STAFF']


def test_filter_chunks_public_only(chunks):
    visible = filter_chunks(chunks, frozenset({'public'}))
    assert [chunk['id'] for chunk in visible] == ['C-PUB']


def test_resolve_citations_uses_visible_sources(chunks, allowed_scopes):
    visible = filter_chunks(chunks, allowed_scopes)
    assert resolve_citations(['C-STAFF'], visible) == ['policy.md#staff']


@pytest.mark.parametrize('source_id', ['C-FAKE', 'C-HR'])
def test_resolve_citations_rejects_missing_or_restricted_id(
    chunks, allowed_scopes, source_id
):
    visible = filter_chunks(chunks, allowed_scopes)
    with pytest.raises(ValueError):
        resolve_citations([source_id], visible)


def test_can_spend_at_limit():
    assert can_spend(2, 90, 10, max_calls=3, max_tokens=100) is True


@pytest.mark.parametrize('used_calls,used_tokens,new_tokens', [
    (3, 90, 10),
    (2, 90, 11),
    (2, 90, -1),
])
def test_can_spend_rejects_excess_or_invalid_request(
    used_calls, used_tokens, new_tokens
):
    assert can_spend(
        used_calls, used_tokens, new_tokens, max_calls=3, max_tokens=100
    ) is False


Verified course plan date: 2026-10-23