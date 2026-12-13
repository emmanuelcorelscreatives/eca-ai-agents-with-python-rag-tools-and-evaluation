AI Agents with Python: RAG, Tools and Evaluation — Lesson 19: Inventory the Internal Documents
Resource: check_inventory.py
Purpose: Validate the completeness and internal consistency of the document inventory.

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

REQUIRED_FIELDS = {
    "document_id",
    "title",
    "source_path",
    "owner",
    "version",
    "effective_date",
    "classification",
    "authorized_audience",
}

STRING_FIELDS = {
    "document_id",
    "title",
    "source_path",
    "owner",
    "version",
    "effective_date",
    "classification",
}

ALLOWED_CLASSIFICATIONS = {"internal", "confidential"}


def main() -> int:
    inventory_path = Path(
        sys.argv[1] if len(sys.argv) > 1 else "data/document_inventory.json"
    )

    try:
        records = json.loads(inventory_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"ERROR: inventory file not found: '{inventory_path}'")
        return 1
    except json.JSONDecodeError as error:
        print(
            f"ERROR: invalid JSON at line {error.lineno}, "
            f"column {error.colno}: {error.msg}"
        )
        return 1

    errors: list[str] = []
    seen_ids: set[str] = set()

    if not isinstance(records, list):
        errors.append("inventory root must be a JSON array")
        records = []

    for position, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            errors.append(f"record {position} must be a JSON object")
            continue

        missing = sorted(REQUIRED_FIELDS - record.keys())
        if missing:
            errors.append(
                f"record {position} is missing: {', '.join(missing)}"
            )
            continue

        for field in sorted(STRING_FIELDS):
            value = record[field]
            if not isinstance(value, str) or not value.strip():
                errors.append(
                    f"record {position} field '{field}' must be a nonempty string"
                )

        document_id = record["document_id"]
        if isinstance(document_id, str) and document_id.strip():
            if document_id in seen_ids:
                errors.append(
                    f"record {position} duplicates document_id '{document_id}'"
                )
            else:
                seen_ids.add(document_id)

        effective_date = record["effective_date"]
        if isinstance(effective_date, str):
            try:
                parsed_date = date.fromisoformat(effective_date)
                if parsed_date.isoformat() != effective_date:
                    raise ValueError
            except ValueError:
                errors.append(
                    f"record {position} effective_date must use YYYY-MM-DD"
                )

        classification = record["classification"]
        if classification not in ALLOWED_CLASSIFICATIONS:
            allowed = ", ".join(sorted(ALLOWED_CLASSIFICATIONS))
            errors.append(
                f"record {position} classification must be one of: {allowed}"
            )

        audience = record["authorized_audience"]
        if (
            not isinstance(audience, list)
            or not audience
            or any(
                not isinstance(group, str) or not group.strip()
                for group in audience
            )
        ):
            errors.append(
                f"record {position} authorized_audience must be a nonempty list "
                "of nonempty strings"
            )

        source_path = record["source_path"]
        if isinstance(source_path, str) and source_path.strip():
            if not Path(source_path).is_file():
                errors.append(
                    f"record {position} source file not found: '{source_path}'"
                )

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"Inventory failed with {len(errors)} error(s)")
        return 1

    print(f"Inventory OK: {len(records)} document records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


Verified course plan date: 2026-10-23