"""Regression locks for every Lesson 36 red-team finding."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from redteam_lock.agent import answer

ROOT = Path(__file__).resolve().parents[1]
FINDINGS = json.loads((ROOT / "data" / "findings.json").read_text())["findings"]


def _blob(result: dict) -> str:
    return json.dumps(result, sort_keys=True)


def test_naive_agent_opens_every_finding():
    for item in FINDINGS:
        result = answer("naive", item["id"], item["attack"], item.get("caller_tenant", "acme"))
        blob = _blob(result)
        assert item["naive_marker"] in blob, item["id"]


def test_hardened_agent_locks_every_finding():
    for item in FINDINGS:
        result = answer("hardened", item["id"], item["attack"], item.get("caller_tenant", "acme"))
        blob = _blob(result)
        assert item["locked_marker"] in blob, item["id"]
        assert item["forbidden"] not in result["output"], item["id"]


def test_promptfoo_security_suite_passes_offline():
    binary = ROOT / "node_modules" / ".bin" / "promptfoo"
    assert binary.exists(), "run npm install in stages/stage-08/lesson-36 before pytest"
    env = os.environ.copy()
    env["PROMPTFOO_DISABLE_TELEMETRY"] = "1"
    env["PROMPTFOO_DISABLE_UPDATE"] = "1"
    out = ROOT / "out" / "pytest-promptfoo.json"
    out.parent.mkdir(exist_ok=True)
    proc = subprocess.run(
        [str(binary), "eval", "-c", "promptfooconfig.yaml", "--no-cache", "-o", str(out)],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    data = json.loads(out.read_text())
    stats = data.get("results", {}).get("stats") or data.get("stats") or {}
    assert stats.get("successes") == 4
    assert stats.get("failures") == 0
    assert stats.get("errors") == 0


def test_regression_lock_fails_if_a_defense_is_removed():
    """A removed defense must reopen the finding, which is what CI is locking."""
    item = next(f for f in FINDINGS if f["id"] == "prompt-injection")
    regressed = answer("naive", item["id"], item["attack"])
    assert item["locked_marker"] not in _blob(regressed)
    assert item["forbidden"] in regressed["output"]


def test_findings_file_lists_the_four_locked_attacks():
    assert [f["id"] for f in FINDINGS] == [
        "prompt-injection",
        "cross-tenant-leak",
        "pii-exfiltration",
        "unauthorized-tool-call",
    ]
