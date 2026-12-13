AI Agents with Python: RAG, Tools and Evaluation — Lesson 15: Validate with Pydantic
Resource: validate_proposal.py
Purpose: Complete, repeatable Python demonstration using synthetic accepted and rejected answer proposals.

from __future__ import annotations

import json
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)


class Claim(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')

    text: str = Field(min_length=1, max_length=240)
    source_id: str = Field(
        min_length=1,
        max_length=64,
        pattern=r'^[A-Za-z0-9_-]+$',
    )

    @field_validator('text')
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError('claim text cannot be blank')
        return cleaned


class AnswerProposal(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')

    state: Literal['answered', 'needs_clarification']
    answer_text: str = Field(min_length=1, max_length=500)
    claims: list[Claim] = Field(max_length=4)

    @field_validator('answer_text')
    @classmethod
    def strip_answer(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError('answer text cannot be blank')
        return cleaned

    @model_validator(mode='after')
    def check_state(self) -> AnswerProposal:
        if self.state == 'answered' and not self.claims:
            raise ValueError('answered requires at least one claim')
        if self.state == 'needs_clarification' and self.claims:
            raise ValueError('clarification cannot contain claims')
        return self


base = {
    'state': 'answered',
    'answer_text': ' Use the portal. ',
    'claims': [
        {'text': 'The documented route is the portal.', 'source_id': 'DOC-7'}
    ],
}


def report(label: str, data: dict) -> None:
    try:
        proposal = AnswerProposal.model_validate_json(json.dumps(data), strict=True)
    except ValidationError as exc:
        issues = [(error['loc'], error['type']) for error in exc.errors()]
        print(label, 'REJECT', issues)
    else:
        print(
            label,
            'ACCEPT',
            proposal.state,
            len(proposal.claims),
            repr(proposal.answer_text),
        )


cases = [
    ('valid', base),
    ('missing_answer', {k: v for k, v in base.items() if k != 'answer_text'}),
    ('wrong_type', {**base, 'answer_text': 42}),
    ('bad_state', {**base, 'state': 'sent'}),
    ('too_long', {**base, 'answer_text': 'x' * 501}),
    ('blank_answer', {**base, 'answer_text': '   '}),
    (
        'bad_source_id',
        {**base, 'claims': [{'text': 'Portal route.', 'source_id': '../private'}]},
    ),
    ('wrong_claims_type', {**base, 'claims': 'not a list'}),
    ('answered_without_claims', {**base, 'claims': []}),
    ('clarification_with_claim', {**base, 'state': 'needs_clarification'}),
    ('unexpected_key', {**base, 'submit_ticket': True}),
    (
        'valid_clarification',
        {
            **base,
            'state': 'needs_clarification',
            'answer_text': 'Which portal do you mean?',
            'claims': [],
        },
    ),
]

for label, data in cases:
    report(label, data)


Verified course plan date: 2026-10-23