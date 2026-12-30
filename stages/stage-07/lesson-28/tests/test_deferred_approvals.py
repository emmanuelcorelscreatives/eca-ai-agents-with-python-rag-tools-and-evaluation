import os

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")

from pydantic_ai import DeferredToolRequests, DeferredToolResults, ToolApproved, ToolDenied
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel

from helpdesk_agent.agent import PROVIDER_MODEL, agent
from helpdesk_agent.demo import hold_write, naive_script, review_script
from helpdesk_agent.naive import naive_agent
from helpdesk_agent.store import WRITES, reset_writes


def test_naive_write_runs_without_review():
    reset_writes()
    with naive_agent.override(model=FunctionModel(naive_script)):
        result = naive_agent.run_sync("Draft a ticket for the printer")
    assert result.output == "Ticket drafted without review."
    assert WRITES == ["Printer offline"]


def test_write_is_held_until_review():
    reset_writes()
    result = hold_write()
    assert isinstance(result.output, DeferredToolRequests)
    assert result.output.approvals[0].tool_name == "draft_ticket"
    assert result.output.approvals[0].args == {"title": "Printer offline"}
    assert WRITES == []

    # TestModel is also offline. It proposes draft_ticket with the placeholder title "a",
    # and requires_approval=True still holds that write.
    reset_writes()
    with agent.override(model=TestModel()):
        held = agent.run_sync("Draft a ticket")
    assert isinstance(held.output, DeferredToolRequests)
    assert held.output.approvals[0].tool_name == "draft_ticket"
    assert held.output.approvals[0].args == {"title": "a"}
    assert WRITES == []


def test_approval_executes_the_held_write():
    reset_writes()
    held = hold_write()
    call_id = held.output.approvals[0].tool_call_id
    decisions = DeferredToolResults(approvals={call_id: ToolApproved()})
    with agent.override(model=FunctionModel(review_script)):
        result = agent.run_sync(message_history=held.all_messages(), deferred_tool_results=decisions)
    assert result.output == "finished: drafted: Printer offline"
    assert WRITES == ["Printer offline"]


def test_denial_does_not_execute_the_held_write():
    reset_writes()
    held = hold_write()
    call_id = held.output.approvals[0].tool_call_id
    decisions = DeferredToolResults(
        approvals={call_id: ToolDenied("Reviewer denied the printer ticket.")}
    )
    with agent.override(model=FunctionModel(review_script)):
        result = agent.run_sync(message_history=held.all_messages(), deferred_tool_results=decisions)
    assert result.output == "finished: Reviewer denied the printer ticket."
    assert WRITES == []


def test_provider_name_is_recorded_and_agent_has_no_live_model():
    assert PROVIDER_MODEL == "openai:gpt-4.1"
    assert agent.model is None
