AI Agents with Python: RAG, Tools and Evaluation — Lesson 67: Unit-Test Deterministic Components
Resource: rules.py
Purpose: Self-contained example functions for running the unit-test exercise; replace with existing application functions where appropriate.

def parse_tool_call(proposal):
    if not isinstance(proposal, dict):
        raise ValueError('Proposal must be an object')
    name = proposal.get('name')
    arguments = proposal.get('arguments')
    if not isinstance(name, str) or not name or not isinstance(arguments, dict):
        raise ValueError('Invalid tool-call shape')
    return name, arguments


def validate_answer(answer):
    if not isinstance(answer, dict):
        raise ValueError('Answer must be an object')
    if answer.get('status') not in {'answered', 'insufficient_evidence'}:
        raise ValueError('Invalid answer status')
    claims = answer.get('claims')
    if not isinstance(claims, list):
        raise ValueError('Claims must be a list')
    for claim in claims:
        if not isinstance(claim, dict):
            raise ValueError('Invalid claim')
        text = claim.get('text')
        source_ids = claim.get('source_ids')
        if not isinstance(text, str) or not text.strip():
            raise ValueError('Invalid claim text')
        if not isinstance(source_ids, list) or not all(
            isinstance(source_id, str) and source_id for source_id in source_ids
        ):
            raise ValueError('Invalid source IDs')
    return answer


def filter_chunks(chunks, allowed_scopes):
    return [chunk for chunk in chunks if chunk['scope'] in allowed_scopes]


def resolve_citations(source_ids, visible_chunks):
    locations = {chunk['id']: chunk['location'] for chunk in visible_chunks}
    if any(source_id not in locations for source_id in source_ids):
        raise ValueError('Source ID is not available')
    return [locations[source_id] for source_id in source_ids]


def can_spend(used_calls, used_tokens, new_tokens, *, max_calls, max_tokens):
    return (
        used_calls >= 0
        and used_tokens >= 0
        and new_tokens >= 0
        and used_calls < max_calls
        and used_tokens + new_tokens <= max_tokens
    )


Verified course plan date: 2026-10-23