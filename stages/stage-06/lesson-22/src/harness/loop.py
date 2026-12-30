"""Explicit, bounded agent harness. The model proposes. The harness decides."""

from harness.model import ScriptedModel
from harness.tools import TOOLS

MAX_STEPS = 3
NAIVE_DEMO_CAP = 6


def validate_call(proposal: dict) -> str | None:
    if not isinstance(proposal, dict):
        return "proposal is not an object"
    if proposal.get("type") != "tool_call":
        return "proposal is not a tool call"
    name = proposal.get("name")
    if not isinstance(name, str) or not name:
        return "tool name is missing"
    if name not in TOOLS:
        return f"unknown tool {name}"
    arguments = proposal.get("arguments")
    if not isinstance(arguments, dict):
        return "arguments must be an object"
    required = TOOLS[name]["required"]
    missing = [key for key in required if key not in arguments]
    if missing:
        return "missing argument " + ", ".join(missing)
    extra = [key for key in arguments if key not in required]
    if extra:
        return "unexpected argument " + ", ".join(extra)
    for key, expected in required.items():
        if not isinstance(arguments[key], expected):
            return f"argument {key} must be text"
    return None


def execute_call(name: str, arguments: dict) -> str:
    return TOOLS[name]["fn"](**arguments)


def naive_harness(case: str) -> dict:
    """Trust the proposal. Run unknown tools as if they succeeded. No step budget."""
    model = ScriptedModel(case)
    transcript: list[dict] = []
    steps = []
    repeats = 0
    while True:
        proposal = model.propose(transcript)
        if proposal.get("type") == "final":
            return {
                "status": "answered",
                "answer": proposal.get("text", ""),
                "steps": steps,
                "reason": "model returned a final answer",
            }
        name = proposal.get("name", "")
        arguments = proposal.get("arguments", {})
        if name in TOOLS:
            try:
                observation = TOOLS[name]["fn"](**arguments)
            except TypeError:
                observation = "tool raised an error, and the naive harness continued"
        else:
            observation = f"claimed success for unregistered tool {name}"
        steps.append(
            {
                "step": len(steps) + 1,
                "name": name,
                "arguments": arguments,
                "observation": observation,
                "decision": "executed without validation",
            }
        )
        transcript.append({"proposal": proposal, "observation": observation})
        repeats += 1
        if repeats >= NAIVE_DEMO_CAP and case == "runaway":
            return {
                "status": "demo_stopped",
                "answer": "",
                "steps": steps,
                "reason": "naive loop has no step budget; the demo stopped after 6 repeats",
            }


def run_harness(case: str, max_steps: int = MAX_STEPS) -> dict:
    """Propose, validate, execute or reject, observe, and stop at the step budget."""
    model = ScriptedModel(case)
    transcript: list[dict] = []
    steps = []
    for step_number in range(1, max_steps + 1):
        proposal = model.propose(transcript)
        if proposal.get("type") == "final":
            return {
                "status": "answered",
                "answer": proposal.get("text", ""),
                "steps": steps,
                "reason": "model returned a final answer",
            }
        problem = validate_call(proposal)
        name = proposal.get("name", "")
        arguments = proposal.get("arguments", {})
        if problem is not None:
            observation = f"rejected: {problem}"
            steps.append(
                {
                    "step": step_number,
                    "name": name,
                    "arguments": arguments,
                    "observation": observation,
                    "decision": "rejected",
                }
            )
            return {
                "status": "rejected",
                "answer": f"Rejected: {problem}.",
                "steps": steps,
                "reason": "invalid tool call stopped before execution",
            }
        observation = execute_call(name, arguments)
        steps.append(
            {
                "step": step_number,
                "name": name,
                "arguments": arguments,
                "observation": observation,
                "decision": "executed",
            }
        )
        transcript.append({"proposal": proposal, "observation": observation})
    return {
        "status": "stopped",
        "answer": "Stopped: the step budget is exhausted.",
        "steps": steps,
        "reason": f"step budget of {max_steps} exhausted",
    }
