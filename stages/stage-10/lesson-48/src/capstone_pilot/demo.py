"""Deterministic CLI demos for DeepEval, Promptfoo CI, OpenTelemetry spans, and the Pilot Runbook."""
import argparse
from capstone_pilot.ci_gate import check_runbook, run_ci_gate
from capstone_pilot.eval_suite import run_deepeval_suite
from capstone_pilot.promptfoo_runner import run_promptfoo_suite
from capstone_pilot.telemetry import run_traced_request


def run_case(case: str) -> None:
    if case == "eval":
        r = run_deepeval_suite()
        print(f"DEEPEVAL AVG: {r['avg_score']} PASSED: {r['passed']}")
        for c in r["cases"]:
            print(f"  {c['case_id']}: score={c['score']} citations={c['citations']} action={c['ticket_action']}")
    elif case == "promptfoo":
        r = run_promptfoo_suite()
        print(f"PROMPTFOO: {r['passed_count']}/{r['total']} PASSED: {r['passed']}")
        for t in r["tests"]:
            print(f"  [{'PASS' if t['passed'] else 'FAIL'}] {t['description']}")
    elif case == "trace":
        r = run_traced_request("Contact nadia.okafor@example.com about broken laptop ORD-8821", "ORD-8821")
        print(f"SPANS EXPORTED: {len(r['spans'])}")
        for s in r["spans"]:
            print(f"  SPAN {s['name']}: {s['attributes']}")
    elif case == "runbook":
        rb = check_runbook()
        gate = run_ci_gate()
        print(f"RUNBOOK CHECK: passed={rb['passed']} missing={rb['missing_sections']}")
        print(f"CI RELEASE DECISION: {gate['decision']} | deepeval={gate['deepeval_avg']} | promptfoo={gate['promptfoo_passed']} | otel_spans={gate['otel_spans']}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--case", choices=["eval", "promptfoo", "trace", "runbook"], required=True)
    run_case(p.parse_args().case)
