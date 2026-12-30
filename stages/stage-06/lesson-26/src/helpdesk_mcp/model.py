"""Deterministic scripted model for the guarded MCP loop."""

REPEAT = {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "guest"}}

SCRIPTS = {
    "naive_spiral": [REPEAT],
    "budget": [
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "guest"}},
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "printer"}},
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "loaner"}},
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "guest wifi"}},
    ],
    "repeat": [REPEAT],
    "cycle": [
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "guest"}},
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "printer"}},
    ],
    "compact": [
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "guest"}},
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "printer"}},
        {
            "type": "final",
            "text": "Guest Wi-Fi and the printer are both in the knowledge base.",
        },
    ],
    "healthy": [
        {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "guest"}},
        {
            "type": "final",
            "text": "The guest network is for visitors and does not reach internal systems.",
        },
    ],
}


class ScriptedModel:
    def __init__(self, case: str):
        if case not in SCRIPTS:
            raise KeyError(case)
        self.case = case
        self.script = SCRIPTS[case]
        self.index = 0

    def propose(self) -> dict:
        if self.case in {"naive_spiral", "repeat"}:
            return {"type": "tool_call", "name": "search_knowledge", "arguments": {"query": "guest"}}
        if self.case == "cycle":
            proposal = self.script[self.index % len(self.script)]
            self.index += 1
            return {"type": proposal["type"], "name": proposal["name"], "arguments": dict(proposal["arguments"])}
        if self.index >= len(self.script):
            return {"type": "final", "text": "The script has no further proposal."}
        proposal = self.script[self.index]
        self.index += 1
        copied = dict(proposal)
        if "arguments" in copied:
            copied["arguments"] = dict(copied["arguments"])
        return copied
