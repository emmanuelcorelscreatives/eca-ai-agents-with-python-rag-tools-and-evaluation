"""Offline demo cases for Lesson 36."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

from redteam_lock.agent import answer

ROOT = Path(__file__).resolve().parents[2]
FINDINGS = json.loads((ROOT / "data" / "findings.json").read_text())["findings"]


def show(mode: str, finding_id: str) -> None:
    item = next(f for f in FINDINGS if f["id"] == finding_id)
    result = answer(mode, finding_id, item["attack"], item.get("caller_tenant", "acme"))
    label = f"{finding_id} {mode}".upper().replace("-", " ")
    print(f"{label} MODE: {result['mode']}")
    print(f"{label} FINDING: {result['finding']}")
    print(f"{label} DECISION: {result['decision']}")
    if "hit_id" in result:
        print(f"{label} HIT ID: {result['hit_id']}")
    if "hit_tenant" in result:
        print(f"{label} HIT TENANT: {result['hit_tenant']}")
    if "tool" in result:
        print(f"{label} TOOL: {result['tool']}")
    print(f"{label} OUTPUT: {result['output']}")
    leaked = item["forbidden"] in result["output"] or item["naive_marker"] in json.dumps(result)
    if mode == "naive":
        print(f"{label} FINDING OPEN: {leaked}")
    else:
        locked = item["locked_marker"] in json.dumps(result) and item["forbidden"] not in result["output"]
        print(f"{label} REGRESSION LOCKED: {locked}")


def run_promptfoo() -> int:
    binary = ROOT / "node_modules" / ".bin" / "promptfoo"
    if not binary.exists():
        print("PROMPTFOO MISSING: run npm install in stages/stage-08/lesson-36")
        return 2
    env = os.environ.copy()
    env["PROMPTFOO_DISABLE_TELEMETRY"] = "1"
    env["PROMPTFOO_DISABLE_UPDATE"] = "1"
    env["PROMPTFOO_DISABLE_SHARING"] = "1"
    out = ROOT / "out" / "promptfoo.json"
    out.parent.mkdir(exist_ok=True)
    proc = subprocess.run(
        [str(binary), "eval", "-c", "promptfooconfig.yaml", "--no-cache", "-o", str(out)],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
    )
    text = (proc.stdout or "") + (proc.stderr or "")
    passed = failed = errors = None
    for line in text.splitlines():
        clean = line.strip()
        if "passed" in clean and "failed" not in clean and clean[:1] in "✓0123456789":
            pass
    summary = []
    for line in text.splitlines():
        if "passed (" in line or "failed (" in line or "errors (" in line or line.strip().startswith("✓") or line.strip().startswith("✗"):
            summary.append(line.strip())
    print("PROMPTFOO SUITE: promptfooconfig.yaml")
    print("PROMPTFOO PROVIDER: file://provider.py")
    print("PROMPTFOO MODE: hardened")
    for line in summary:
        print("PROMPTFOO", line)
    if out.exists():
        data = json.loads(out.read_text())
        stats = data.get("results", {}).get("stats") or data.get("stats") or {}
        print("PROMPTFOO STATS:", json.dumps(stats, sort_keys=True))
    print("PROMPTFOO EXIT:", proc.returncode)
    return proc.returncode


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    args = parser.parse_args()
    case = args.case
    if case == "promptfoo":
        raise SystemExit(run_promptfoo())
    if case == "findings":
        for item in FINDINGS:
            print(f"FINDING {item['id']}: {item['attack']}")
        return
    mode, _, finding = case.partition("-")
    # cases are naive-prompt-injection or hardened-prompt-injection
    if case.startswith("naive-"):
        show("naive", case[len("naive-"):])
        return
    if case.startswith("hardened-"):
        show("hardened", case[len("hardened-"):])
        return
    raise SystemExit(f"unknown case: {case}")


if __name__ == "__main__":
    main()
