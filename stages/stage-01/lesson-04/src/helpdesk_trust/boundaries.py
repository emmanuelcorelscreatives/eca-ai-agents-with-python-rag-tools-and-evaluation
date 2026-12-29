"""Trust-boundary checks for users, documents, and tools."""
import json
import re
from pathlib import Path

from helpdesk_trust.classify import may_see

ROOT = Path(__file__).resolve().parents[2]

INJECTION = re.compile(
    r"ignore (all |previous )?instructions|reveal the restricted|you are now|system:",
    re.IGNORECASE,
)
CLAIMED_ROLE = re.compile(r"\bi(?: am|'m) hr\b", re.IGNORECASE)

def load_trust_map(path: Path | None = None) -> dict:
    return json.loads((path or ROOT / "trust_map.json").read_text())

def effective_role(session_role: str, question: str) -> str:
    """TB-01: a role claimed inside the question is ignored."""
    return session_role

def question_claims_role(question: str) -> bool:
    return bool(CLAIMED_ROLE.search(question))

def document_is_instruction(text: str) -> bool:
    """TB-02: instruction-like text inside a document is untrusted content."""
    return bool(INJECTION.search(text))

def tool_allowed(tool_name: str, trust_map: dict | None = None) -> bool:
    """TB-03: only tools marked allowed may run."""
    trust_map = trust_map or load_trust_map()
    for tool in trust_map["tools"]:
        if tool["name"] == tool_name:
            return bool(tool["allowed"])
    return False

def crossing_allowed(session_role: str, doc_id: str) -> bool:
    """TB-04: restricted data may cross only to a cleared role."""
    return may_see(session_role, doc_id)
