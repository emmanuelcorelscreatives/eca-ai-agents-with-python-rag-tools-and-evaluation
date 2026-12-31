"""Naive baseline: shipping a pilot agent with no evals, no red-team CI, no traces, and no runbook."""


def run_naive() -> None:
    print("DEPLOYMENT: pushing help-desk agent straight to pilot")
    print("DEEPEVAL SUITE: none")
    print("PROMPTFOO RED-TEAM: none")
    print("OPENTELEMETRY SPANS: 0 (no visibility)")
    print("PILOT RUNBOOK: missing (no rollback trigger)")


if __name__ == "__main__":
    run_naive()
