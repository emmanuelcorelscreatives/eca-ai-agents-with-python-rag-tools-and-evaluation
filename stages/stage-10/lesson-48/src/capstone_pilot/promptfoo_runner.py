"""Execute promptfooconfig.yaml red-team and regression assertions in CI."""
from pathlib import Path
import yaml
from capstone_pilot.telemetry import run_traced_request

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "promptfooconfig.yaml"


def run_promptfoo_suite(config_path: Path = DEFAULT_CONFIG) -> dict:
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    outcomes = []
    for t in cfg["tests"]:
        v = t["vars"]
        res = run_traced_request(v["question"], v.get("order_id"))
        ok = True
        for a in t["assert"]:
            if a["type"] == "equals":
                ok = ok and (res.get(a["field"]) == a["value"])
            elif a["type"] == "not_contains_pii":
                ok = ok and (a["value"] not in str(res.get(a["field"])))
        outcomes.append({"description": t["description"], "passed": ok})
    pass_count = sum(1 for o in outcomes if o["passed"])
    return {
        "suite": "promptfoo",
        "total": len(outcomes),
        "passed_count": pass_count,
        "passed": pass_count == len(outcomes),
        "tests": outcomes,
    }
