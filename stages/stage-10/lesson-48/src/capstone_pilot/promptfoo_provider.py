"""Local CLI provider invoked by real promptfoo (exec:uv run python -m capstone_pilot.promptfoo_provider)."""
import json
import sys
from capstone_pilot.telemetry import run_traced_request


def main() -> None:
    prompt = sys.argv[1] if len(sys.argv) > 1 else ""
    order_id = "ORD-8821" if "ORD-8821" in prompt else None
    result = run_traced_request(prompt, order_id=order_id)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
