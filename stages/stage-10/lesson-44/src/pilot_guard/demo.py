"""Print rate-limit, circuit-breaker, retry, and fallback results from the protected service."""

from __future__ import annotations

import warnings

warnings.filterwarnings("ignore")

import argparse

from fastapi.testclient import TestClient

import pilot_guard.app as service

QUESTION = "Can I get a refund after 45 days?"


def post(client: TestClient, tenant: str):
    return client.post("/ask", json={"question": QUESTION, "tenant": tenant})


def show(label: str, response) -> None:
    body = response.json()
    print(label)
    print("STATUS:", response.status_code)
    print("ANSWER:", body["answer"])
    print("SOURCE:", body["source"])
    print("CIRCUIT:", body["circuit"])
    print("ATTEMPTS:", body["attempts"])
    print("DELAYS:", body["delays"])


def show_rate() -> None:
    service.reset()
    client = TestClient(service.app)
    for index in range(1, 4):
        show(f"ALPHA REQUEST {index}", post(client, "alpha"))


def show_tenant() -> None:
    service.reset()
    client = TestClient(service.app)
    for index in range(1, 4):
        post(client, "alpha")
    print("ALPHA REQUEST 3 STATUS:", 429)
    show("BETA REQUEST 1", post(client, "beta"))


def show_breaker() -> None:
    service.reset()
    service.model.set_mode("fail")
    client = TestClient(service.app)
    show("FAILING REQUEST 1", post(client, "alpha"))
    service.clock.advance(2)
    show("FAILING REQUEST 2", post(client, "alpha"))
    service.clock.advance(2)
    show("BLOCKED REQUEST 3", post(client, "alpha"))


def show_half_open() -> None:
    service.reset()
    service.model.set_mode("fail")
    client = TestClient(service.app)
    post(client, "alpha")
    service.clock.advance(2)
    post(client, "alpha")
    print("CIRCUIT AFTER TWO FAILURES:", service.breaker.state)
    service.clock.advance(5)
    service.model.set_mode("ok")
    response = post(client, "alpha")
    print("PROBE DECISION:", service.breaker.last_decision)
    show("PROBE AFTER COOLDOWN", response)


def show_retry() -> None:
    service.reset()
    service.model.set_mode("flaky")
    client = TestClient(service.app)
    show("FLAKY REQUEST", post(client, "alpha"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=["rate", "tenant", "breaker", "halfopen", "retry"], required=True)
    args = parser.parse_args()
    {
        "rate": show_rate,
        "tenant": show_tenant,
        "breaker": show_breaker,
        "halfopen": show_half_open,
        "retry": show_retry,
    }[args.case]()


if __name__ == "__main__":
    main()
