"""Command-line entry point: show the active provider and ask it one question.

    uv run python -m helpdesk_workspace.cli
    uv run python -m helpdesk_workspace.cli --provider ollama
    uv run python -m helpdesk_workspace.cli --show-config
"""

from __future__ import annotations

import argparse
import sys

from helpdesk_workspace.config import ConfigError, load_config
from helpdesk_workspace.providers import ProviderError, build_provider

DEFAULT_QUESTION = "How do I connect to the company VPN?"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Help-desk workspace provider check")
    parser.add_argument("--provider", choices=["mock", "ollama", "openai_compatible"])
    parser.add_argument("--question", default=DEFAULT_QUESTION)
    parser.add_argument("--show-config", action="store_true", help="print the safe config summary and exit")
    args = parser.parse_args(argv)

    try:
        config = load_config(provider_override=args.provider)
    except ConfigError as exc:
        print(f"CONFIG ERROR: {exc}")
        return 2

    print("ACTIVE CONFIG:", config.safe_summary())
    if args.show_config:
        return 0

    provider = build_provider(config)
    print(f"QUESTION: {args.question}")
    try:
        reply = provider.complete(args.question)
    except ProviderError as exc:
        print(f"PROVIDER ERROR: {exc}")
        return 1
    print(f"REPLY from {reply.provider} ({reply.model}): {reply.text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
