"""Print the blueprint and the acceptance contract in a readable form."""
from __future__ import annotations

import argparse

from helpdesk_contract.checks import BLUEPRINT_PATH, CONTRACT_PATH, load_json


def show_blueprint(bp: dict) -> None:
    print(f"BLUEPRINT: {bp['blueprint']} (version {bp['version']})")
    print(f"  purpose : {bp['purpose']}")
    for u in bp["users"]:
        print(f"  user    : role={u['role']:<8} may_see={', '.join(u['may_see'])}")
    print(f"  inputs  : {', '.join(bp['inputs'])}")
    print(f"  status  : {', '.join(bp['outputs']['status'])}")
    print(f"  fields  : {', '.join(bp['outputs']['fields'])}")
    for rule in bp["knowledge"]["rules"]:
        print(f"  rule    : {rule}")
    print(f"  allowed : {'; '.join(bp['allowed_actions'])}")
    print(f"  forbid  : {'; '.join(bp['forbidden_actions'])}")
    print(f"  limits  : max_steps={bp['limits']['max_steps']}")


def show_contract(c: dict) -> None:
    print(f"CONTRACT: {c['contract']} (version {c['version']})")
    print(f"  {c['principle']}")
    for k in c["criteria"]:
        print(f"  {k['id']} [{k['severity']:<8}] {k['name']}: {k['rule']}")
    b = c["failure_budget"]
    print(f"  FAILURE BUDGET: critical={b['critical']}  major={b['major']}  minor={b['minor']}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--blueprint", action="store_true")
    ap.add_argument("--contract", action="store_true")
    args = ap.parse_args()
    both = not (args.blueprint or args.contract)
    if args.blueprint or both:
        show_blueprint(load_json(BLUEPRINT_PATH))
    if args.contract or both:
        show_contract(load_json(CONTRACT_PATH))


if __name__ == "__main__":
    main()
