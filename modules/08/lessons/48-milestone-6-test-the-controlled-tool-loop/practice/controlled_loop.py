from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Call:
    name: str
    arguments: object


@dataclass(frozen=True)
class ToolResult:
    status: Literal['ok', 'malformed', 'denied', 'failed']
    value: str = ''


@dataclass(frozen=True)
class RunResult:
    state: Literal['completed', 'stopped']
    results: tuple[ToolResult, ...]
    stop_reason: Literal['done', 'malformed', 'denied', 'failed', 'step_limit']


def dispatch(call: Call, scope: str) -> ToolResult:
    # Also validate at this public boundary; callers need not use run().
    if (not isinstance(call, Call) or not isinstance(call.name, str)
            or not isinstance(call.arguments, dict)):
        return ToolResult('malformed')
    if call.name == 'document_search':
        if set(call.arguments) != {'doc_id'} or not isinstance(call.arguments['doc_id'], str):
            return ToolResult('malformed')
        if scope != 'employee' or call.arguments['doc_id'] != 'policy-public':
            return ToolResult('denied')
        return ToolResult('ok', 'Use published reset steps.')

    if call.name == 'ticket_draft':
        if set(call.arguments) != {'summary'} or not isinstance(call.arguments['summary'], str):
            return ToolResult('malformed')
        if not call.arguments['summary'].strip():
            return ToolResult('malformed')
        if scope != 'employee':
            return ToolResult('denied')
        return ToolResult('ok', 'Draft preview: ' + call.arguments['summary'])

    return ToolResult('malformed')


def run(model, dispatcher, scope: str, max_steps: int = 2) -> RunResult:
    if max_steps < 1:
        raise ValueError('max_steps must be positive')

    results: list[ToolResult] = []
    for _ in range(max_steps):
        try:
            proposed = model(tuple(results))
        except Exception:
            return RunResult('stopped', tuple(results), 'failed')

        if proposed is None:
            return RunResult('completed', tuple(results), 'done')

        if (not isinstance(proposed, Call)
                or not isinstance(proposed.name, str)
                or not isinstance(proposed.arguments, dict)):
            results.append(ToolResult('malformed'))
            return RunResult('stopped', tuple(results), 'malformed')

        try:
            result = dispatcher(proposed, scope)
        except Exception:
            result = ToolResult('failed')

        if (not isinstance(result, ToolResult)
                or result.status not in ('ok', 'malformed', 'denied', 'failed')):
            result = ToolResult('failed')

        results.append(result)
        if result.status != 'ok':
            return RunResult('stopped', tuple(results), result.status)

    return RunResult('stopped', tuple(results), 'step_limit')


