AI Agents with Python: RAG, Tools and Evaluation — Lesson 10: Set Timeouts and Bounded Retries
Resource: model_retry.py
Purpose: Complete bounded-retry implementation and OpenAI model-call adapter. SDK retry and timeout settings follow the official Python library documentation. ([github.com](https://github.com/openai/openai-python?ref=hai-hai))

from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from math import isfinite
from random import uniform
from time import monotonic, sleep

from openai import APIConnectionError, APIStatusError


class TransientModelFailure(Exception):
    def __init__(self, kind: str, retry_after: float | None = None):
        super().__init__(kind)
        self.retry_after = retry_after


class RetryStopped(Exception):
    pass


def retry_model(
    operation,
    *,
    max_attempts=3,
    budget=15.0,
    attempt_timeout=4.0,
    pause=sleep,
):
    if max_attempts < 1 or budget <= 0 or attempt_timeout <= 0:
        raise ValueError('Retry settings must be positive')

    deadline = monotonic() + budget
    for attempt in range(1, max_attempts + 1):
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise RetryStopped('Time budget exhausted before another attempt')

        try:
            return operation(min(attempt_timeout, remaining))
        except TransientModelFailure as error:
            if attempt == max_attempts:
                raise RetryStopped('Attempt limit reached') from error

            base = min(4.0, 0.5 * 2 ** (attempt - 1))
            if error.retry_after is None:
                delay = base * uniform(0.75, 1.25)
            else:
                delay = error.retry_after + uniform(0.0, 0.25)

            if delay >= deadline - monotonic():
                raise RetryStopped('Retry delay exceeds time budget') from error
            pause(delay)


def retry_after_seconds(headers):
    value = headers.get('retry-after')
    if value is None:
        return None
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        try:
            when = parsedate_to_datetime(value)
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            seconds = (when - datetime.now(timezone.utc)).total_seconds()
        except (TypeError, ValueError, OverflowError):
            return None
    return max(0.0, seconds) if isfinite(seconds) else None


def model_attempt(client, question: str, model: str):
    # This operation requests one model response; it executes no external tools.
    def once(timeout: float):
        try:
            return client.with_options(
                max_retries=0, timeout=timeout
            ).responses.create(
                model=model, input=question, store=False
            )
        except APIConnectionError as error:
            raise TransientModelFailure('network or timeout') from error
        except APIStatusError as error:
            status = error.status_code
            if status == 429:
                # Some 429 errors require action, not a later retry.
                nonretryable_codes = {
                    'credit_balance_exhausted',
                    'organization_spend_limit_exceeded',
                    'project_spend_limit_exceeded',
                    'organization_usage_limit_exceeded',
                    'insufficient_quota',
                }
                if error.code in nonretryable_codes or error.type == 'insufficient_quota':
                    raise
                if error.code != 'slow_down' and error.type != 'rate_limit_error':
                    raise
            elif status != 408 and status < 500:
                raise

            hint = retry_after_seconds(error.response.headers)
            raise TransientModelFailure(f'HTTP {status}', hint) from error

    return once


# In the existing adapter, after loading its configured client and model:
# response = retry_model(model_attempt(client, question, model))


Verified course plan date: 2026-10-23