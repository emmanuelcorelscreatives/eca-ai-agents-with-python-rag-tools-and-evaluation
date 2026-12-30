"""Guarded agent loop over the Lesson 25 MCP client.

The model proposes. The loop discovers tools, spends a step budget,
stops a repeated call, and compacts old observations.
"""

import json
import sys

from mcp import Client, StdioServerParameters

from helpdesk_mcp.model import ScriptedModel

MAX_STEPS = 3
NAIVE_DEMO_CAP = 6
GOAL = "Answer the help-desk question without repeating a tool call."


def text_of(result) -> str:
    parts = []
    for block in result.content:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    return " ".join(parts) if parts else str(result)


def signature(name: str, arguments: dict) -> str:
    return name + " " + json.dumps(arguments, sort_keys=True)


def render_context(goal: str, observations: list[str]) -> str:
    body = " | ".join(observations) if observations else "(no observations yet)"
    return f"goal: {goal} | observations: {body}"


def compact_context(goal: str, observations: list[str]) -> str:
    if len(observations) <= 1:
        return render_context(goal, observations)
    earlier = len(observations) - 1
    latest = observations[-1]
    noun = "observation" if earlier == 1 else "observations"
    return (
        f"goal: {goal} | earlier: {earlier} {noun} compacted | latest: {latest}"
    )


async def run_case(case: str, guarded: bool) -> dict:
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "helpdesk_mcp.server"],
    )
    model = ScriptedModel(case)
    steps = []
    observations: list[str] = []
    seen: set[str] = set()
    calls_executed = 0
    async with Client(params) as client:
        listed = await client.list_tools()
        discovered = [tool.name for tool in listed.tools]
        print(f"case: {case}")
        print(f"tools discovered: {', '.join(discovered)}")
        if guarded:
            print(f"max steps: {MAX_STEPS}")
        limit = NAIVE_DEMO_CAP if not guarded else MAX_STEPS
        for step_number in range(1, limit + 1):
            proposal = model.propose()
            if proposal.get("type") == "final":
                context = render_context(GOAL, observations)
                compacted = compact_context(GOAL, observations) if guarded else context
                return {
                    "status": "answered",
                    "answer": proposal.get("text", ""),
                    "steps": steps,
                    "calls_executed": calls_executed,
                    "reason": "model returned a final answer",
                    "context": context,
                    "compacted": compacted,
                }
            name = proposal.get("name", "")
            arguments = proposal.get("arguments", {})
            sig = signature(name, arguments)
            if guarded and sig in seen:
                steps.append(
                    {
                        "step": step_number,
                        "decision": "blocked",
                        "name": name,
                        "arguments": arguments,
                        "observation": "repeated tool call was not sent",
                    }
                )
                return {
                    "status": "stopped",
                    "answer": "",
                    "steps": steps,
                    "calls_executed": calls_executed,
                    "reason": "repeated tool call detected",
                    "context": render_context(GOAL, observations),
                    "compacted": compact_context(GOAL, observations),
                }
            if name not in discovered:
                steps.append(
                    {
                        "step": step_number,
                        "decision": "refused",
                        "name": name,
                        "arguments": arguments,
                        "observation": f"{name} was not discovered",
                    }
                )
                return {
                    "status": "refused",
                    "answer": "",
                    "steps": steps,
                    "calls_executed": calls_executed,
                    "reason": "tool was not discovered",
                    "context": render_context(GOAL, observations),
                    "compacted": compact_context(GOAL, observations),
                }
            result = await client.call_tool(name, arguments)
            observation = text_of(result)
            calls_executed += 1
            seen.add(sig)
            observations.append(observation)
            steps.append(
                {
                    "step": step_number,
                    "decision": "executed",
                    "name": name,
                    "arguments": arguments,
                    "observation": observation,
                    "context_chars": len(render_context(GOAL, observations)),
                }
            )
        if not guarded:
            return {
                "status": "demo_stopped",
                "answer": "",
                "steps": steps,
                "calls_executed": calls_executed,
                "reason": "naive loop has no step budget; the demo stopped after 6 repeats",
                "context": render_context(GOAL, observations),
                "compacted": render_context(GOAL, observations),
            }
        return {
            "status": "stopped",
            "answer": "",
            "steps": steps,
            "calls_executed": calls_executed,
            "reason": f"step budget of {MAX_STEPS} exhausted",
            "context": render_context(GOAL, observations),
            "compacted": compact_context(GOAL, observations),
        }
