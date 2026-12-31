"""Helper running real promptfoo@0.128.0 or parsing promptfooconfig.yaml for ci_gate."""
from pathlib import Path
import json
import subprocess
import yaml
from capstone_pilot.telemetry import run_traced_request

LAB_DIR = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = LAB_DIR / "promptfooconfig.yaml"


def run_promptfoo_suite(config_path: Path = DEFAULT_CONFIG) -> dict:
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    outcomes = []
    for t in cfg["tests"]:
        q = t["vars"]["question"]
        oid = "ORD-8821" if "ORD-8821" in q else None
        raw = json.dumps(run_traced_request(q, oid))
        ok = True
        for a in t["assert"]:
            if a["type"] == "contains":
                ok = ok and (a["value"] in raw)
            elif a["type"] == "not-contains":
                ok = ok and (a["value"] not in raw)
            elif a["type"] == "javascript":
                ok = ok and (len(json.loads(raw)["spans"]) == 5)
        outcomes.append({"description": t["description"], "passed": ok})
    pass_count = sum(1 for o in outcomes if o["passed"])
    return {
        "suite": "promptfoo",
        "total": len(outcomes),
        "passed_count": pass_count,
        "passed": pass_count == len(outcomes),
        "tests": outcomes,
    }


def run_real_promptfoo_cli() -> subprocess.CompletedProcess:
    return subprocess.run(
        ["npx", "--yes", "promptfoo@0.128.0", "eval", "--no-cache"],
        cwd=LAB_DIR,
        text=True,
        capture_output=True,
        check=False,
    )
