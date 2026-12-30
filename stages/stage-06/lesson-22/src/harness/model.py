"""Deterministic scripted model. It proposes tool calls; it never runs them."""

SCRIPTS = {
    "guest_wifi": [
        {"type": "tool_call", "name": "lookup_policy", "arguments": {"topic": "guest_wifi"}},
        {
            "type": "final",
            "text": "The guest network is for visitors and does not reach internal systems.",
        },
    ],
    "unknown_tool": [
        {"type": "tool_call", "name": "reset_password", "arguments": {"user": "ada"}},
        {"type": "final", "text": "Password reset for ada is complete."},
    ],
    "missing_argument": [
        {"type": "tool_call", "name": "lookup_policy", "arguments": {}},
        {
            "type": "final",
            "text": "The policy lookup was rejected because the topic argument was missing.",
        },
    ],
    "wrong_type": [
        {"type": "tool_call", "name": "lookup_policy", "arguments": {"topic": 7}},
        {
            "type": "final",
            "text": "The policy lookup was rejected because topic was not text.",
        },
    ],
    "runaway": [
        {"type": "tool_call", "name": "lookup_policy", "arguments": {"topic": "guest_wifi"}},
    ],
    "ticket": [
        {"type": "tool_call", "name": "ticket_status", "arguments": {"ticket_id": "T-1042"}},
        {"type": "final", "text": "Ticket T-1042 is open and waiting for the network team."},
    ],
}


class ScriptedModel:
    def __init__(self, case: str):
        if case not in SCRIPTS:
            raise KeyError(case)
        self.case = case
        self.script = SCRIPTS[case]
        self.index = 0

    def propose(self, transcript: list[dict]) -> dict:
        if self.case == "runaway":
            return dict(self.script[0])
        if self.index >= len(self.script):
            return {"type": "final", "text": "The script has no further proposal."}
        proposal = self.script[self.index]
        self.index += 1
        return dict(proposal)
