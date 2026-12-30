import os

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")

from pydantic_ai import Agent
from pydantic_ai.exceptions import UnexpectedModelBehavior
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel

from helpdesk_agent.agent import PROVIDER_MODEL, agent, lookup_article
from helpdesk_agent.demo import missing_source, naive_prose, scripted_lookup
from helpdesk_agent.deps import FRONT_DESK, NIGHT_DESK
from helpdesk_agent.models import DeskAnswer


def test_naive_string_cannot_be_split_into_fields():
    naive = Agent(output_type=str, defer_model_check=True)
    with naive.override(model=FunctionModel(naive_prose)):
        result = naive.run_sync("What is the guest network?")
    assert isinstance(result.output, str)
    assert len(result.output.split("|")) == 1


def test_typed_front_desk_returns_structured_answer():
    with agent.override(model=scripted_lookup("guest", FRONT_DESK)):
        result = agent.run_sync("What is the guest network?", deps=FRONT_DESK)
    assert isinstance(result.output, DeskAnswer)
    assert result.output.topic == "guest"
    assert result.output.source == "front-desk"
    assert "visitors" in result.output.answer
    assert result.usage.tool_calls == 1


def test_injected_night_desk_changes_source_and_answer():
    with agent.override(model=scripted_lookup("guest", NIGHT_DESK)):
        result = agent.run_sync("What is the guest network?", deps=NIGHT_DESK)
    assert result.output.source == "night-desk"
    assert "staff escort" in result.output.answer


def test_missing_source_is_rejected():
    strict = Agent(output_type=DeskAnswer, defer_model_check=True, retries=1)
    try:
        with strict.override(model=FunctionModel(missing_source)):
            strict.run_sync("What is the guest network?")
    except UnexpectedModelBehavior as exc:
        assert "output retries" in str(exc)
        assert exc.__cause__ is not None
        assert exc.__cause__.errors()[0]["loc"] == ("source",)
    else:
        raise AssertionError("missing source was accepted")


def test_testmodel_is_deterministic_but_uses_placeholders():
    with agent.override(model=TestModel()):
        first = agent.run_sync("What is the guest network?", deps=FRONT_DESK)
    with agent.override(model=TestModel()):
        second = agent.run_sync("What is the guest network?", deps=FRONT_DESK)
    assert first.output == second.output
    assert first.output.topic == "a"


def test_provider_model_is_configured_but_not_required_offline():
    assert PROVIDER_MODEL == "openai:gpt-4.1"
    assert agent.model is None


def test_lookup_reads_injected_knowledge():
    class Ctx:
        deps = FRONT_DESK

    assert "visitors" in lookup_article(Ctx(), "guest")
    assert lookup_article(Ctx(), "unknown") == "not found"
