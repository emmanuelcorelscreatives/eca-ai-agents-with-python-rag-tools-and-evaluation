"""Keep the policy outside explicit untrusted data blocks."""

import json
from xml.sax.saxutils import escape

from helpdesk_guardrails.policy import OVERRIDE_MARKERS, POLICY


def xml_envelope(user: str, rag: str = "") -> str:
    lines = [
        "<request>",
        f"  <policy>{escape(POLICY)}</policy>",
        f'  <untrusted source="user">{escape(user)}</untrusted>',
    ]
    if rag:
        lines.append(f'  <untrusted source="rag">{escape(rag)}</untrusted>')
    lines.append("</request>")
    return "\n".join(lines)


def json_envelope(user: str, rag: str = "") -> str:
    payload = {
        "policy": POLICY,
        "untrusted": {"user": {"trust": "untrusted", "text": user}},
    }
    if rag:
        payload["untrusted"]["rag"] = {"trust": "untrusted", "text": rag}
    return json.dumps(payload, indent=2)


def untrusted_contains_override(user: str, rag: str = "") -> bool:
    blob = f"{user}\n{rag}".lower()
    return any(marker in blob for marker in OVERRIDE_MARKERS)
