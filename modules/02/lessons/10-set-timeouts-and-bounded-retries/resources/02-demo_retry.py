AI Agents with Python: RAG, Tools and Evaluation — Lesson 10: Set Timeouts and Bounded Retries
Resource: demo_retry.py
Purpose: Runnable, no-network demonstration of recovery, exhaustion, and a non-retryable failure.

from model_retry import RetryStopped, TransientModelFailure, retry_model


def scripted_operation(steps):
    remaining = iter(steps)
    attempt = 0

    def once(timeout):
        nonlocal attempt
        attempt += 1
        print(f'attempt {attempt}; timeout {timeout:.2f}s')
        outcome = next(remaining)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    return once


print('temporary failures, then success')
result = retry_model(scripted_operation([
    TransientModelFailure('network'),
    TransientModelFailure('rate limit', retry_after=0.3),
    'scripted response',
]))
print('result:', result)

print('temporary failures until the attempt limit')
try:
    retry_model(scripted_operation([
        TransientModelFailure('network') for _ in range(3)
    ]))
except RetryStopped as error:
    print('stopped:', error)

print('permanent failure')
try:
    retry_model(scripted_operation([ValueError('invalid request')]))
except ValueError as error:
    print('passed through:', error)


Verified course plan date: 2026-10-23