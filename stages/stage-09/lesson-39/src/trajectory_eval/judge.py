"""Deterministic local judge for DeepEval argument correctness and plan adherence.

ToolCorrectnessMetric compares tool names, arguments, and order in code, so it
does not need a judge to score the trajectory. ArgumentCorrectnessMetric and
PlanAdherenceMetric ask a judge model for verdicts. This judge answers those
prompts locally, so pytest stays offline and repeatable.
"""

from __future__ import annotations

import json
import re

from deepeval.models.base_model import DeepEvalBaseLLM

ORDER_RE = re.compile(r"A-\d+")
TOOL_BLOCK_RE = re.compile(
    r'name="([^"]+)".*?input_parameters=\{(.*?)\}',
    re.S,
)


def order_ids(text: str) -> set[str]:
    return set(ORDER_RE.findall(text))


def extract_json_after(prompt: str, marker: str) -> object | None:
    if marker not in prompt:
        return None
    tail = prompt.rsplit(marker, 1)[1]
    start = tail.find("{")
    if start < 0:
        return None
    decoder = json.JSONDecoder()
    try:
        value, _ = decoder.raw_decode(tail[start:])
    except json.JSONDecodeError:
        return None
    return value


def actual_argument_section(prompt: str) -> str:
    if "===== END OF EXAMPLE ======" in prompt:
        return prompt.split("===== END OF EXAMPLE ======", 1)[1]
    return prompt


def argument_verdicts(prompt: str) -> list[dict[str, str]]:
    section = actual_argument_section(prompt)
    user_ids = set()
    if "Input:" in section:
        user_part = section.split("Input:", 1)[1].split("Tool Calls:", 1)[0]
        user_ids = order_ids(user_part)
    calls_part = section.split("Tool Calls:", 1)[1] if "Tool Calls:" in section else ""
    blocks = TOOL_BLOCK_RE.findall(calls_part)
    verdicts = []
    for _name, params in blocks:
        called_ids = order_ids(params)
        if user_ids and called_ids and called_ids <= user_ids:
            verdicts.append({"verdict": "yes"})
        else:
            verdicts.append({
                "verdict": "no",
                "reason": "The tool call arguments do not use the order id from the user request.",
            })
    if not verdicts:
        return [{"verdict": "no", "reason": "No tool calls were found in the prompt."}]
    return verdicts


def plan_from_trace(trace: object) -> list[str]:
    if isinstance(trace, dict) and isinstance(trace.get("plan"), list):
        return [str(step) for step in trace["plan"]]
    return []


def executed_calls(trace: object) -> list[dict]:
    if isinstance(trace, dict) and isinstance(trace.get("tools_called"), list):
        return [item for item in trace["tools_called"] if isinstance(item, dict)]
    return []


def adherence(trace: object) -> dict:
    calls = executed_calls(trace)
    names = [str(item.get("name", "")) for item in calls]
    called_ids = set()
    for item in calls:
        called_ids |= order_ids(json.dumps(item.get("input_parameters", {})))
    task_ids = order_ids(json.dumps(trace.get("input", ""))) if isinstance(trace, dict) else set()

    if names == ["lookup_order", "check_refund_policy"] and called_ids and task_ids and called_ids <= task_ids:
        return {
            "score": 1.0,
            "reason": "The trace runs lookup_order and then check_refund_policy for order A-1042, matching plan steps 1 and 2.",
        }
    if names == ["check_refund_policy", "lookup_order"]:
        return {
            "score": 0.0,
            "reason": "The trace runs check_refund_policy before lookup_order, so plan steps 1 and 2 are reversed.",
        }
    if names[:1] == ["lookup_order"] and "cancel_order" in names:
        return {
            "score": 0.25,
            "reason": "The trace looks up the order, then calls cancel_order instead of plan step 2, check_refund_policy.",
        }
    if names == ["lookup_order", "check_refund_policy"]:
        return {
            "score": 0.5,
            "reason": "The planned tools run in order, but the arguments use a different order id than plan steps 1 and 2 name.",
        }
    return {
        "score": 0.0,
        "reason": "The executed tools do not follow the declared plan.",
    }


class LocalJudge(DeepEvalBaseLLM):
    """Offline judge. It reads the prompt DeepEval built and returns schema JSON."""

    def load_model(self):
        return self

    def get_model_name(self) -> str:
        return "local-deterministic-judge"

    def generate(self, prompt: str, schema=None, **kwargs) -> str:
        name = getattr(schema, "__name__", "")
        if name == "Task":
            trace = extract_json_after(prompt, "TRACE DATA:")
            task = str(trace.get("input", "")) if isinstance(trace, dict) else ""
            return json.dumps({"task": task or "Can I get a refund for order A-1042?"})
        if name == "AgentPlan":
            trace = extract_json_after(prompt, "TRACE:")
            return json.dumps({"plan": plan_from_trace(trace)})
        if name == "PlanAdherenceScore":
            trace = extract_json_after(prompt, "Execution Trace:")
            return json.dumps(adherence(trace))
        if name == "Verdicts":
            return json.dumps({"verdicts": argument_verdicts(prompt)})
        if name == "ArgumentCorrectnessScoreReason":
            return json.dumps({
                "reason": "The argument correctness score follows whether each tool call used the order id from the request."
            })
        return json.dumps({"reason": "local judge"})

    async def a_generate(self, prompt: str, schema=None, **kwargs) -> str:
        return self.generate(prompt, schema=schema, **kwargs)
