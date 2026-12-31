from fastapi.testclient import TestClient

import pilot_router.app as service

EASY_Q = "Can I get a refund after 45 days?"
HARD_Q = "Handle a damaged item dispute with a policy exception."


def test_easy_question_routes_to_small_model():
    service.reset(limit=0.050)
    client = TestClient(service.app)
    body = client.post("/ask", json={"question": EASY_Q, "tenant": "alpha"}).json()
    assert body["tier"] == "small"
    assert body["model"] == "mini-2027"
    assert body["cost"] == 0.002


def test_hard_question_routes_to_frontier_model():
    service.reset(limit=0.050)
    client = TestClient(service.app)
    body = client.post("/ask", json={"question": HARD_Q, "tenant": "alpha"}).json()
    assert body["tier"] == "frontier"
    assert body["model"] == "frontier-2027"
    assert body["cost"] == 0.030


def test_mixed_workload_saves_seventy_percent():
    service.reset(limit=0.050)
    client = TestClient(service.app)
    for q in [EASY_Q, "Can I get a refund within 30 days?", "What is the refund window?", HARD_Q]:
        res = client.post("/ask", json={"question": q, "tenant": "alpha"})
        assert res.status_code == 200
    assert service.tracker.current_spend("alpha") == 0.036


def test_warning_alert_fires_at_seventy_percent_budget():
    service.reset(limit=0.050)
    client = TestClient(service.app)
    client.post("/ask", json={"question": HARD_Q, "tenant": "alpha"})
    client.post("/ask", json={"question": EASY_Q, "tenant": "alpha"})
    client.post("/ask", json={"question": EASY_Q, "tenant": "alpha"})
    res = client.post("/ask", json={"question": EASY_Q, "tenant": "alpha"}).json()
    assert res["alert"] == "warning"
    assert len(client.get("/alerts").json()) == 1


def test_hard_question_downgrades_when_only_small_fits():
    service.reset(limit=0.050)
    client = TestClient(service.app)
    client.post("/ask", json={"question": HARD_Q, "tenant": "alpha"})
    for _ in range(3):
        client.post("/ask", json={"question": EASY_Q, "tenant": "alpha"})
    body = client.post("/ask", json={"question": HARD_Q, "tenant": "alpha"}).json()
    assert body["tier"] == "small"
    assert body["downgraded"] is True
    assert body["spent"] == 0.038


def test_exhausted_budget_returns_402():
    service.reset(limit=0.030)
    client = TestClient(service.app)
    assert client.post("/ask", json={"question": HARD_Q, "tenant": "beta"}).status_code == 200
    blocked = client.post("/ask", json={"question": EASY_Q, "tenant": "beta"})
    assert blocked.status_code == 402
    assert blocked.json()["alert"] == "exceeded"
