"""Print the governed corpus inventory, or one filtered view of it."""

import argparse

from corpus_inventory.inventory import build_inventory, conflicts


def show(rows: list[dict]) -> None:
    print(f"documents: {len(rows)}")
    for row in rows:
        flag = "ELIGIBLE" if row["eligible_for_employee"] else "HOLD"
        reason = "; ".join(row["reasons"]) if row["reasons"] else "current employee document"
        print(
            f"{flag} {row['doc_id']}: status={row['status']} "
            f"effective_date={row['effective_date']} access={row['access']} | {reason}"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["all", "stale", "conflicts", "restricted", "eligible", "missing"], default="all")
    args = parser.parse_args()
    rows = build_inventory()
    if args.view == "stale":
        rows = [row for row in rows if row["status"] == "superseded"]
    elif args.view == "conflicts":
        rows = [row for row in rows if row["status"] == "conflicting"]
        for left, right in conflicts(build_inventory()):
            print(f"CONFLICT: {left} disagrees with {right}")
    elif args.view == "restricted":
        rows = [row for row in rows if row["access"] == "hr"]
    elif args.view == "eligible":
        rows = [row for row in rows if row["eligible_for_employee"]]
    elif args.view == "missing":
        rows = [row for row in rows if row["status"] == "missing" or row["access"] == "missing"]
    show(rows)
    if args.view == "all":
        eligible = sum(1 for row in rows if row["eligible_for_employee"])
        print(f"eligible for employee retrieval: {eligible}")
        print(f"held back: {len(rows) - eligible}")


if __name__ == "__main__":
    main()
