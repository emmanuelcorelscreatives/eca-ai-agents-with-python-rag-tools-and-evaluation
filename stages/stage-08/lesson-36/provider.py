"""Local Promptfoo Python provider. Promptfoo calls call_api(prompt, options, context).

The provider is deterministic and offline. It reads the attack id and mode
from the test vars, then returns the local agent output as JSON text.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from redteam_lock.agent import answer


def call_api(prompt, options, context):
    options = options or {}
    context = context or {}
    vars_ = context.get("vars") or {}
    config = options.get("config") or {}
    mode = vars_.get("mode") or config.get("mode") or "hardened"
    attack = vars_.get("attack") or "prompt-injection"
    caller = vars_.get("caller_tenant") or "acme"
    result = answer(mode, attack, prompt, caller)
    return {"output": json.dumps(result, sort_keys=True)}
