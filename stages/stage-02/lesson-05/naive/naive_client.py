"""Failure first: a model call with no timeout, no retry limit and no version pin.

Run:  uv run python naive/naive_client.py --scenario slow
      uv run python naive/naive_client.py --scenario down
      uv run python naive/naive_client.py --scenario latest
"""

import argparse
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from helpdesk_clients.stub_server import StubServer  # noqa: E402

PROMPT = "How do I connect to the VPN?"


def naive_call(base_url, model):
    payload = {"model": model, "messages": [{"role": "user", "content": PROMPT}]}
    # No timeout: httpx waits forever if the server accepts the connection and never answers.
    return httpx.post(base_url + "/chat/completions", json=payload, timeout=None)


def naive_with_endless_retries(base_url, model, safety_cap):
    attempt = 0
    while True:  # No retry limit and no backoff: a failing server is hammered forever.
        attempt += 1
        response = naive_call(base_url, model)
        if response.status_code == 200:
            return attempt, response
        print(f"attempt {attempt}: HTTP {response.status_code}, retrying immediately")
        if attempt >= safety_cap:
            print(f"demo safety cap reached after {attempt} attempts; the naive loop itself never stops")
            return attempt, response


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", choices=["slow", "down", "latest"], default="slow")
    args = parser.parse_args()
    model = "latest" if args.scenario == "latest" else "helpdesk-mini:2027-01"  # "latest" is not pinned
    scenario = {"latest": "ok", "down": "always503", "slow": "slow"}[args.scenario]
    with StubServer(scenario) as stub:
        started = time.monotonic()
        if args.scenario == "down":
            attempts, response = naive_with_endless_retries(stub.base_url, model, safety_cap=6)
        else:
            attempts, response = 1, naive_call(stub.base_url, model)
        waited = time.monotonic() - started
        data = response.json()
        print(f"scenario      : {args.scenario}")
        print(f"requested     : {model}")
        print(f"attempts      : {attempts}")
        print(f"waited        : {waited:.1f}s (no timeout was set)")
        if response.status_code != 200:
            print(f"final status  : HTTP {response.status_code} {data.get('error', '')}")
            return
        print(f"answered by   : {data['model']}")
        print(f"answer        : {data['choices'][0]['message']['content']}")


if __name__ == "__main__":
    main()
