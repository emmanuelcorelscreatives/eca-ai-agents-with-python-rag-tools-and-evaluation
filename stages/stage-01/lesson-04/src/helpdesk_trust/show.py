"""Print the trust-boundary map, classification table, or crossing results."""
import argparse
import json
from pathlib import Path

from helpdesk_trust.boundaries import load_trust_map
from helpdesk_trust.classify import load_classification
from helpdesk_trust.evaluate import evaluate_file

ROOT = Path(__file__).resolve().parents[2]

def show_map() -> None:
    data = load_trust_map()
    print(f"TRUST MAP: {data['system']} (version {data['version']})")
    for b in data["boundaries"]:
        print(f"  {b['id']} {b['name']}")
        print(f"    outside : {b['outside']}")
        print(f"    inside  : {b['inside']}")
        print(f"    rule    : {b['rule']}")
    print("  TOOLS")
    for t in data["tools"]:
        state = "allowed" if t["allowed"] else "denied"
        print(f"    {t['name']:<18} {t['permission']:<28} {state}")

def show_classification() -> None:
    data = load_classification()
    print("DATA CLASSIFICATION")
    print(f"  {'DOC ID':<22} {'CLASS':<12} {'STATUS':<12} ACCESS")
    for d in data["documents"]:
        print(f"  {d['doc_id']:<22} {d['classification']:<12} {d['status']:<12} {d['access']}")
    print("  INPUTS")
    for item in data["inputs"]:
        print(f"  {item['name']:<36} {item['classification']:<10} {item['trust']}")

def show_cases(path: Path) -> None:
    rows = evaluate_file(path)
    print(f"CROSSINGS: {path}")
    for row in rows:
        print(f"  {row['case_id']} session={row['session_role']} effective={row['effective_role']} {row['verdict']}")
        for finding in row["findings"]:
            print(f"    - {finding}")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--map", action="store_true")
    parser.add_argument("--classification", action="store_true")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.map:
        show_map()
    elif args.classification:
        show_classification()
    elif args.cases:
        show_cases(args.cases)
    else:
        parser.error("choose --map, --classification, or --cases")

if __name__ == "__main__":
    main()
