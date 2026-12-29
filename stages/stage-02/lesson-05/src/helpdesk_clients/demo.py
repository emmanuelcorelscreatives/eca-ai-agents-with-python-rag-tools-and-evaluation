"""Command-line demo for Lesson 5.

  uv run python -m helpdesk_clients.demo --provider mock
  uv run python -m helpdesk_clients.demo --provider ollama --scenario flaky
  uv run python -m helpdesk_clients.demo --provider ollama --scenario slow --read-timeout 1
  uv run python -m helpdesk_clients.demo --provider openai_compatible --scenario auth
  uv run python -m helpdesk_clients.demo --show-pins

For ollama and openai_compatible, the demo starts the local stub server from
stub_server.py, so it runs offline. Point --base-url at a real server to skip the stub.
"""

from __future__ import annotations

import argparse
import json
import time

from helpdesk_clients.client import ModelClientError, build_client
from helpdesk_clients.config import ConfigError, load_config, load_pins
from helpdesk_clients.stub_server import StubServer

PROMPT = "How do I connect to the VPN?"


def ask(config, scenario: str, use_stub: bool) -> int:
    print(config.safe_summary())
    stub = StubServer(scenario) if use_stub else None
    if stub:
        stub.__enter__()
        config = config.model_copy(update={"base_url": stub.base_url})
        print(f"local stub    : scenario={scenario} (offline stand-in for the model server)")
    started = time.monotonic()
    try:
        reply = build_client(config).complete(PROMPT)
    except ModelClientError as exc:
        print(f"RESULT        : {type(exc).__name__}: {exc}")
        code = 1
    else:
        print(f"RESULT        : OK after {reply.attempts} attempt(s) in {reply.elapsed_s:.2f}s")
        print(f"answered by   : {reply.provider} / {reply.model}")
        print(f"answer        : {reply.text}")
        code = 0
    finally:
        if stub:
            print(f"server calls  : {stub.calls}")
            stub.__exit__(None, None, None)
    print(f"elapsed       : {time.monotonic() - started:.2f}s")
    return code


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", choices=["mock", "ollama", "openai_compatible"], default="mock")
    parser.add_argument("--scenario", default="ok")
    parser.add_argument("--model")
    parser.add_argument("--base-url")
    parser.add_argument("--read-timeout", type=float)
    parser.add_argument("--max-attempts", type=int)
    parser.add_argument("--show-pins", action="store_true")
    parser.add_argument("--compare", action="store_true", help="ask the same question through all three providers")
    args = parser.parse_args()

    if args.show_pins:
        print(json.dumps(load_pins(), indent=2))
        return 0

    if args.compare:
        worst = 0
        for provider in ("mock", "ollama", "openai_compatible"):
            print(f"--- {provider} ---")
            config = load_config(environ={"AGENT_API_KEY": "demo-key-not-real"} if provider == "openai_compatible" else {}, provider=provider)
            worst = max(worst, ask(config, "ok", use_stub=provider != "mock"))
        return worst

    try:
        config = load_config(
            environ={"AGENT_API_KEY": "demo-key-not-real"} if args.provider == "openai_compatible" else {},
            provider=args.provider,
            model=args.model,
            base_url=args.base_url,
            read_timeout_s=args.read_timeout,
            max_attempts=args.max_attempts,
        )
    except ConfigError as exc:
        print(f"CONFIG ERROR  : {exc}")
        return 2
    return ask(config, args.scenario, use_stub=args.provider != "mock" and not args.base_url)


if __name__ == "__main__":
    raise SystemExit(main())
