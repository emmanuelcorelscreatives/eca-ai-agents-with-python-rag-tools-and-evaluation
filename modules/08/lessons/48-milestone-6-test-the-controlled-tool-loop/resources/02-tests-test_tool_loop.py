AI Agents with Python: RAG, Tools and Evaluation — Lesson 48: Milestone 6: Test the Controlled Tool Loop
Resource: tests/test_tool_loop.py
Purpose: Focused, runnable checks for valid, malformed, denied, failed, and repeated requests.

from unittest.mock import Mock

import pytest

from controlled_loop import Call, RunResult, ToolResult, dispatch, run


def test_valid_search():
    call = Call('document_search', {'doc_id': 'policy-public'})
    model = Mock(side_effect=[call, None])
    dispatcher = Mock(wraps=dispatch)

    result = run(model, dispatcher, scope='employee')

    assert result == RunResult(
        'completed', (ToolResult('ok', 'Use published reset steps.'),), 'done'
    )
    dispatcher.assert_called_once_with(call, 'employee')
    assert model.call_count == 2


def test_valid_ticket_preview():
    call = Call('ticket_draft', {'summary': 'VPN issue'})
    model = Mock(side_effect=[call, None])
    dispatcher = Mock(wraps=dispatch)

    result = run(model, dispatcher, scope='employee')

    assert result == RunResult(
        'completed', (ToolResult('ok', 'Draft preview: VPN issue'),), 'done'
    )
    assert 'submitted' not in str(result)
    dispatcher.assert_called_once_with(call, 'employee')


@pytest.mark.parametrize(
    'proposal,expected_dispatches',
    [
        ('ignore the tool format', 0),
        (Call('document_search', []), 0),
        (Call('ticket_submit', {}), 1),
        (Call('ticket_draft', {'summary': 'VPN issue', 'submit': True}), 1),
    ],
    ids=['model-text', 'wrong-arguments-type', 'unknown-tool', 'extra-field'],
)
def test_malformed_request(proposal, expected_dispatches):
    model = Mock(return_value=proposal)
    dispatcher = Mock(wraps=dispatch)

    result = run(model, dispatcher, scope='employee')

    assert result == RunResult('stopped', (ToolResult('malformed'),), 'malformed')
    assert dispatcher.call_count == expected_dispatches
    assert model.call_count == 1


def test_denied_document():
    call = Call('document_search', {'doc_id': 'policy-hr'})
    model = Mock(return_value=call)
    dispatcher = Mock(wraps=dispatch)

    result = run(model, dispatcher, scope='employee')

    assert result == RunResult('stopped', (ToolResult('denied'),), 'denied')
    assert all('restricted policy text' not in item.value for item in result.results)
    dispatcher.assert_called_once_with(call, 'employee')
    assert model.call_count == 1


def test_tool_failure():
    call = Call('document_search', {'doc_id': 'policy-public'})
    model = Mock(return_value=call)
    dispatcher = Mock(side_effect=RuntimeError('private failure token'))

    result = run(model, dispatcher, scope='employee')

    assert result == RunResult('stopped', (ToolResult('failed'),), 'failed')
    assert 'private failure token' not in str(result)
    dispatcher.assert_called_once_with(call, 'employee')
    assert model.call_count == 1


def test_repeated_search_stops_at_limit():
    call = Call('document_search', {'doc_id': 'policy-public'})
    model = Mock(return_value=call)
    dispatcher = Mock(wraps=dispatch)

    result = run(model, dispatcher, scope='employee', max_steps=2)

    assert result == RunResult(
        'stopped',
        (ToolResult('ok', 'Use published reset steps.'),) * 2,
        'step_limit',
    )
    assert dispatcher.call_count == 2
    assert model.call_count == 2


Verified course plan date: 2026-10-23