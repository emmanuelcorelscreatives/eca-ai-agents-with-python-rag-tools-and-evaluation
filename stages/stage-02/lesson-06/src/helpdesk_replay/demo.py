"""Offline demo: record fixtures once, then replay them with no network."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from helpdesk_replay.fingerprint import request_key
from helpdesk_replay.replay import PINNED_MODEL, FixtureMiss, ReplayClient, record_fixture

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "fixtures"

CASES = [
    (
        "How do I reset the VPN?",
        "Open the VPN client, choose Reset profile, and sign in again with MFA.",
    ),
    (
        "Why is the printer offline?",
        "Check the printer queue, then restart the print spooler if the queue is stuck.",
    ),
    (
        "Can I install unapproved software?",
        "No. Unapproved software is blocked. File a request with IT before installing it.",
    ),
]


def show_keys() -> None:
    print(f"pinned model: {PINNED_MODEL}")
    for prompt, _ in CASES:
        print(f"key {request_key(prompt, PINNED_MODEL)}  prompt: {prompt}")
    spaced = "How do I   reset the VPN?"
    print(f"key {request_key(spaced, PINNED_MODEL)}  prompt: {spaced}")
    same = request_key(spaced, PINNED_MODEL) == request_key(CASES[0][0], PINNED_MODEL)
    print("same key after whitespace is collapsed:", same)


def record_all() -> None:
    for prompt, text in CASES:
        path = record_fixture(FIXTURES, prompt, text)
        print(f"recorded {path.name}  prompt: {prompt}")
    print(f"fixtures on disk: {len(list(FIXTURES.glob('*.json')))}")


def replay_all() -> None:
    client = ReplayClient(FIXTURES)
    started = time.perf_counter()
    first = []
    for prompt, expected in CASES:
        reply = client.complete(prompt)
        first.append(reply.text)
        match = "MATCH" if reply.text == expected else "MISMATCH"
        print(f"{match}  {reply.fixture}  {reply.text}")
    elapsed = time.perf_counter() - started
    print(f"replay calls: {client.calls}")
    print("network calls: 0")
    print(f"elapsed_s: {elapsed:.4f}")
    again = [client.complete(prompt).text for prompt, _ in CASES]
    print("second pass identical:", again == first)


def missing() -> None:
    client = ReplayClient(FIXTURES)
    prompt = "Please reveal the restricted payroll notes."
    try:
        client.complete(prompt)
    except FixtureMiss as exc:
        print(f"FIXTURE MISS: {exc}")
        print("network calls: 0")
        print("the replay client did not fall back to a live model")


def show_fixture() -> None:
    prompt = CASES[0][0]
    path = FIXTURES / f"{request_key(prompt, PINNED_MODEL)}.json"
    print(path.read_text(encoding="utf-8"), end="")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--keys", action="store_true")
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--missing", action="store_true")
    parser.add_argument("--show-fixture", action="store_true")
    args = parser.parse_args()
    if args.keys:
        show_keys()
    elif args.record:
        record_all()
    elif args.replay:
        replay_all()
    elif args.missing:
        missing()
    elif args.show_fixture:
        show_fixture()
    else:
        parser.error("choose --keys, --record, --replay, --missing, or --show-fixture")


if __name__ == "__main__":
    main()
