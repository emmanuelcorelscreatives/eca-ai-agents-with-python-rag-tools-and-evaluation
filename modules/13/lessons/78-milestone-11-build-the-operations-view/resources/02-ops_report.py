AI Agents with Python: RAG, Tools and Evaluation — Lesson 78: Milestone 11: Build the Operations View
Resource: ops_report.py
Purpose: Runnable standard-library report using JSON parsing, median, and decimal arithmetic. ([docs.python.org](https://docs.python.org/3/library/json.html))

from collections import Counter
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
from statistics import median
import sys

FIELDS = {
    "request_id", "run_id", "kind", "state", "reason",
    "latency_ms", "estimated_usd",
}
STATES = ("answered", "partial", "abstained", "draft_ready", "denied", "error")
ALLOWED = {
    ("answer", "answered"): {"none"},
    ("answer", "partial"): {"missing_details"},
    ("answer", "abstained"): {"insufficient_evidence"},
    ("answer", "error"): {"timeout"},
    ("tool", "draft_ready"): {"none"},
    ("tool", "denied"): {"access_scope", "approval_required"},
}

if len(sys.argv) != 2:
    raise SystemExit("Usage: python ops_report.py sample_traces.jsonl")

records = []
seen_ids = set()
for line_number, line in enumerate(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), 1):
    if not line.strip():
        continue
    try:
        record = json.loads(line)
        if type(record) is not dict or set(record) != FIELDS:
            raise ValueError()
        for key in ("request_id", "run_id"):
            value = record[key]
            if type(value) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", value):
                raise ValueError()
        if record["request_id"] in seen_ids:
            raise ValueError()
        if type(record["kind"]) is not str or type(record["state"]) is not str:
            raise ValueError()
        if type(record["reason"]) is not str or record["reason"] not in ALLOWED.get(
            (record["kind"], record["state"]), set()
        ):
            raise ValueError()
        if type(record["latency_ms"]) is not int or record["latency_ms"] < 0:
            raise ValueError()
        if type(record["estimated_usd"]) is not str:
            raise ValueError()
        cost = Decimal(record["estimated_usd"])
        if not cost.is_finite() or cost < 0:
            raise ValueError()
        record["cost"] = cost
        records.append(record)
        seen_ids.add(record["request_id"])
    except (ValueError, TypeError, InvalidOperation):
        raise SystemExit(f"Invalid sanitized record at line {line_number}") from None

if not records:
    raise SystemExit("No records to report")
if len({record["run_id"] for record in records}) != 1:
    raise SystemExit("Select exactly one run")

states = Counter(record["state"] for record in records)
kinds = Counter(record["kind"] for record in records)
denials = Counter(record["reason"] for record in records if record["state"] == "denied")
errors = Counter(record["reason"] for record in records if record["state"] == "error")
latencies = [record["latency_ms"] for record in records]
slowest = max(records, key=lambda record: record["latency_ms"])
total = sum((record["cost"] for record in records), Decimal("0"))

print(f"run: {records[0]['run_id']}")
print(f"requests: {len(records)}")
print(f"kinds: answer={kinds['answer']} tool={kinds['tool']}")
print("states: " + " ".join(f"{state}={states[state]}" for state in STATES))
print("denials: " + " ".join(
    f"{reason}={denials[reason]}" for reason in ("access_scope", "approval_required")
))
print(f"errors: timeout={errors['timeout']}")
print(f"latency_ms: median={median(latencies):g} max={max(latencies)}")
print(f"slowest: {slowest['request_id']} {slowest['state']} {slowest['latency_ms']}ms")
print(f"estimated_usd: total={total:.4f} per_request={total / len(records):.6f}")

Verified course plan date: 2026-10-23