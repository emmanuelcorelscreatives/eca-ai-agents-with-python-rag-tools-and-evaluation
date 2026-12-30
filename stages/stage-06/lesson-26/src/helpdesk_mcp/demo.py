"""Show the naive spiral, then the guarded loop."""

import argparse
import asyncio
import json

from helpdesk_mcp.loop import run_case
from helpdesk_mcp.model import SCRIPTS

CASES = ["naive_spiral", "budget", "repeat", "cycle", "compact", "healthy"]


def show(record: dict, guarded: bool) -> None:
    for item in record["steps"]:
        args = json.dumps(item["arguments"], sort_keys=True)
        print(f"step {item['step']}: {item['decision']} {item['name']} {args}")
        print(f"  observation: {item['observation']}")
        if "context_chars" in item:
            print(f"  context chars: {item['context_chars']}")
    if record["answer"]:
        print(f"answer: {record['answer']}")
    if guarded and record["status"] in {"answered", "stopped"}:
        print(f"context before compaction: {record['context']}")
        print(f"context chars before compaction: {len(record['context'])}")
        print(f"context after compaction: {record['compacted']}")
        print(f"context chars after compaction: {len(record['compacted'])}")
    elif not guarded:
        print(f"context chars: {len(record['context'])}")
    label = "GUARD" if guarded else "NAIVE"
    print(f"calls executed: {record['calls_executed']}")
    print(f"{label} RESULT: {record['status']}, {record['reason']}")


async def main_async(case: str) -> None:
    guarded = case != "naive_spiral"
    record = await run_case(case, guarded=guarded)
    show(record, guarded)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    asyncio.run(main_async(args.case))


if __name__ == "__main__":
    main()
