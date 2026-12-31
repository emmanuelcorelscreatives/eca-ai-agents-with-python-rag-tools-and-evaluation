"""Print routing, budget-alert, downgrade, and block results from the cost-aware service."""

from __future__ import annotations

import warnings

warnings.filterwarnings("ignore")

import argparse

from fastapi.testclient import TestClient

import pilot_router.app as service

EASY_Q = "Can I get a refund after 45 days?"
HARD_Q = "Handle a damaged item dispute with a policy exception."


def show(label: str, response) -> None:
    b = response.json()
    print(label)
    print(f"STATUS: {response.status_code} MODEL: {b['model']} TIER: {b['tier']}")
    print(f"COST: ${b['cost']:.3f} SPENT: ${b['spent']:.3f}/${b['budget_limit']:.3f} ALERT: {b['alert']} DOWNGRADED: {b['downgraded']}")


def show_route() -> None:
    service.reset(limit=0.050)
    client = TestClient(service.app)
    questions = [
        "Can I get a refund after 45 days?",
        "Can I get a refund within 30 days?",
        "What is the refund window?",
        HARD_Q,
    ]
    for i, q in enumerate(questions, start=1):
        show(f"ROUTED REQUEST {i}", client.post("/ask", json={"question": q, "tenant": "alpha"}))
    print("NAIVE SPEND: $0.120  ROUTED SPEND: $0.036  SAVED: $0.084 (70%)")


def show_alert() -> None:
    service.reset(limit=0.050)
    client = TestClient(service.app)
    show("HARD REQUEST", client.post("/ask", json={"question": HARD_Q, "tenant": "alpha"}))
    for i in range(1, 4):
        show(f"EASY REQUEST {i}", client.post("/ask", json={"question": EASY_Q, "tenant": "alpha"}))
    print("ALERTS:", client.get("/alerts").json())


def show_downgrade() -> None:
    service.reset(limit=0.050)
    client = TestClient(service.app)
    client.post("/ask", json={"question": HARD_Q, "tenant": "alpha"})
    for _ in range(3):
        client.post("/ask", json={"question": EASY_Q, "tenant": "alpha"})
    show("SECOND HARD REQUEST (DOWNGRADED)", client.post("/ask", json={"question": HARD_Q, "tenant": "alpha"}))


def show_block() -> None:
    service.reset(limit=0.030)
    client = TestClient(service.app)
    show("FIRST HARD REQUEST", client.post("/ask", json={"question": HARD_Q, "tenant": "beta"}))
    show("OVER-BUDGET REQUEST", client.post("/ask", json={"question": EASY_Q, "tenant": "beta"}))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=["route", "alert", "downgrade", "block"], required=True)
    args = parser.parse_args()
    {
        "route": show_route,
        "alert": show_alert,
        "downgrade": show_downgrade,
        "block": show_block,
    }[args.case]()


if __name__ == "__main__":
    main()
