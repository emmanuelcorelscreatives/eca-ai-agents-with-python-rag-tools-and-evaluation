"""Show loose parsing, then strict Pydantic validation of answers and tickets."""

import argparse
import json
from pathlib import Path

from pydantic import ValidationError

from helpdesk_schemas.models import Answer, Ticket

SAMPLES = Path("samples")


def load(name: str) -> str:
    return (SAMPLES / name).read_text(encoding="utf-8")


def show_errors(exc: ValidationError) -> None:
    print(f"VALIDATION FAILED: {exc.error_count()} error(s)")
    for err in exc.errors():
        loc = ".".join(str(part) for part in err["loc"]) or "(model)"
        print(f"  {loc}: {err['msg']}")


def validate_answer(name: str) -> None:
    print(f"file: samples/{name}")
    try:
        answer = Answer.model_validate_json(load(name))
    except ValidationError as exc:
        show_errors(exc)
        return
    print("VALID ANSWER")
    print(f"text: {answer.text}")
    print(f"citations: {len(answer.citations)}")
    print(f"confidence: {answer.confidence}")
    print(f"abstained: {answer.abstained}")
    if answer.citations:
        cite = answer.citations[0]
        print(f"first citation: {cite.source_id} [{cite.start}:{cite.end}]")


def validate_ticket(name: str) -> None:
    print(f"file: samples/{name}")
    try:
        ticket = Ticket.model_validate_json(load(name))
    except ValidationError as exc:
        show_errors(exc)
        return
    print("VALID TICKET")
    print(f"ticket_id: {ticket.ticket_id}")
    print(f"category: {ticket.category.value}")
    print(f"priority: {ticket.priority.value}")
    print(f"summary: {ticket.summary}")
    print(f"answer citations: {len(ticket.answer.citations)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--answer", metavar="FILE")
    parser.add_argument("--ticket", metavar="FILE")
    parser.add_argument("--schema", action="store_true")
    args = parser.parse_args()
    if args.schema:
        print(json.dumps(Answer.model_json_schema(), indent=2))
        return
    if args.answer:
        validate_answer(args.answer)
        return
    if args.ticket:
        validate_ticket(args.ticket)
        return
    parser.error("choose --answer, --ticket, or --schema")


if __name__ == "__main__":
    main()
