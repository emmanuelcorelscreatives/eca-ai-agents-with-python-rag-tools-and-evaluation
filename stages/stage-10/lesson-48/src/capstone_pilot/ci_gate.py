"""Unified CI quality gate and restricted-pilot runbook readiness check."""
from pathlib import Path
from capstone_pilot.eval_suite import run_deepeval_suite
from capstone_pilot.promptfoo_runner import run_promptfoo_suite
from capstone_pilot.telemetry import run_traced_request

RUNBOOK_PATH = Path(__file__).resolve().parents[2] / "PILOT_RUNBOOK.md"
REQUIRED_SECTIONS = (
    "Go / No-Go Release Gates",
    "Pilot Scope & Traffic Limits",
    "Incident Response & Rollback Triggers",
)


def check_runbook(path: Path = RUNBOOK_PATH) -> dict:
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    missing = [s for s in REQUIRED_SECTIONS if s not in text]
    return {"exists": path.exists(), "missing_sections": missing, "passed": path.exists() and not missing}


def run_ci_gate() -> dict:
    de = run_deepeval_suite()
    pf = run_promptfoo_suite()
    tr = run_traced_request("My broken laptop from ORD-8821 arrived cracked.", "ORD-8821")
    rb = check_runbook()
    otel_ok = len(tr["spans"]) >= 4 and "helpdesk.request" in [s["name"] for s in tr["spans"]]
    overall = de["passed"] and pf["passed"] and otel_ok and rb["passed"]
    return {
        "decision": "GO" if overall else "NO-GO",
        "deepeval_avg": de["avg_score"],
        "promptfoo_passed": f"{pf['passed_count']}/{pf['total']}",
        "otel_spans": len(tr["spans"]),
        "runbook_passed": rb["passed"],
        "passed": overall,
    }
