"""Offline Lesson 27 demos. FunctionModel and TestModel never call a provider."""

import argparse
import os

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
os.environ.setdefault("PYDANTIC_AI_NO_VERSION_CHECK", "1")

import pydantic_ai
from pydantic import ValidationError
from pydantic_ai import Agent
from pydantic_ai.exceptions import UnexpectedModelBehavior
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel

from helpdesk_agent.agent import PROVIDER_MODEL, agent
from helpdesk_agent.deps import FRONT_DESK, NIGHT_DESK, HelpDeskDeps
from helpdesk_agent.models import DeskAnswer


def scripted_lookup(topic: str, deps: HelpDeskDeps):
    turns = {"n": 0}

    def script(messages, info):
        turns["n"] += 1
        if turns["n"] == 1:
            return ModelResponse(parts=[ToolCallPart(tool_name="lookup_article", args={"topic": topic})])
        answer = deps.knowledge.get(topic, "not found")
        output_name = info.output_tools[0].name
        return ModelResponse(
            parts=[
                ToolCallPart(
                    tool_name=output_name,
                    args={"topic": topic, "answer": answer, "source": deps.desk_name},
                )
            ]
        )

    return FunctionModel(script)


def naive_prose(messages, info):
    return ModelResponse(
        parts=[TextPart(content="The guest network is for visitors and does not reach internal systems.")]
    )


def missing_source(messages, info):
    output_name = info.output_tools[0].name
    return ModelResponse(
        parts=[ToolCallPart(tool_name=output_name, args={"topic": "guest", "answer": "visitors"})]
    )


def print_answer(label: str, output: DeskAnswer) -> None:
    print(f"{label} type: {type(output).__name__}")
    print(f"topic: {output.topic}")
    print(f"answer: {output.answer}")
    print(f"source: {output.source}")


def case_naive() -> None:
    naive = Agent(output_type=str, defer_model_check=True)
    with naive.override(model=FunctionModel(naive_prose)):
        result = naive.run_sync("What is the guest network?")
    text = result.output
    print("NAIVE OUTPUT TYPE:", type(text).__name__)
    print("RAW:", text)
    parts = text.split("|")
    print("SPLIT PARTS:", len(parts))
    if len(parts) != 3:
        print("NAIVE PARSE FAILED: expected topic|answer|source, got", len(parts), "part")


def case_typed(deps: HelpDeskDeps, label: str) -> DeskAnswer:
    with agent.override(model=scripted_lookup("guest", deps)):
        result = agent.run_sync("What is the guest network?", deps=deps)
    print_answer(label, result.output)
    print("requests:", result.usage.requests)
    print("tool calls:", result.usage.tool_calls)
    return result.output


def case_invalid() -> None:
    strict = Agent(output_type=DeskAnswer, defer_model_check=True, retries=1)
    try:
        with strict.override(model=FunctionModel(missing_source)):
            strict.run_sync("What is the guest network?")
    except UnexpectedModelBehavior as exc:
        print("TYPED RESULT: rejected")
        print("error:", type(exc).__name__)
        print(str(exc))
        cause = exc.__cause__
        if isinstance(cause, ValidationError):
            err = cause.errors()[0]
            print("validation:", err["loc"][0], err["msg"])


def case_testmodel() -> None:
    with agent.override(model=TestModel()):
        result = agent.run_sync("What is the guest network?", deps=FRONT_DESK)
    print_answer("TESTMODEL", result.output)
    print("TESTMODEL NOTE: placeholder values, not the guest article")


def case_provider() -> None:
    print("provider model:", PROVIDER_MODEL)
    print("lab model: FunctionModel or TestModel")
    print("provider called: no")
    print("OPENAI_API_KEY required for a live run: yes")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--case",
        required=True,
        choices=["naive", "typed", "night", "invalid", "testmodel", "provider", "version"],
    )
    args = parser.parse_args()
    if args.case == "version":
        print("pydantic-ai", pydantic_ai.__version__)
    elif args.case == "naive":
        case_naive()
    elif args.case == "typed":
        case_typed(FRONT_DESK, "FRONT DESK")
    elif args.case == "night":
        front = case_typed(FRONT_DESK, "FRONT DESK")
        print("---")
        night = case_typed(NIGHT_DESK, "NIGHT DESK")
        print("desk changed:", "yes" if front.source != night.source else "no")
    elif args.case == "invalid":
        case_invalid()
    elif args.case == "testmodel":
        case_testmodel()
    elif args.case == "provider":
        case_provider()


if __name__ == "__main__":
    main()
