from fastapi.testclient import TestClient

import pilot_guard.app as service

QUESTION = "Can I get a refund after 45 days?"


def post(client, tenant="alpha"):
    return client.post("/ask", json={"question": QUESTION, "tenant": tenant})


def test_third_alpha_request_is_rate_limited():
    service.reset()
    client = TestClient(service.app)
    assert post(client).status_code == 200
    assert post(client).status_code == 200
    limited = post(client)
    assert limited.status_code == 429
    assert limited.json()["source"] == "rate-limit"


def test_other_tenant_keeps_its_own_bucket():
    service.reset()
    client = TestClient(service.app)
    post(client, "alpha")
    post(client, "alpha")
    assert post(client, "alpha").status_code == 429
    beta = post(client, "beta")
    assert beta.status_code == 200
    assert beta.json()["source"] == "refund-agent"


def test_two_failed_requests_open_the_circuit():
    service.reset()
    service.model.set_mode("fail")
    client = TestClient(service.app)
    first = post(client)
    assert first.json()["source"] == "fallback"
    assert first.json()["circuit"] == "closed"
    service.clock.advance(2)
    second = post(client)
    assert second.json()["circuit"] == "open"
    service.clock.advance(2)
    blocked = post(client)
    assert blocked.json()["source"] == "fallback"
    assert blocked.json()["attempts"] == 0
    assert blocked.json()["circuit"] == "open"


def test_half_open_probe_closes_the_circuit():
    service.reset()
    service.model.set_mode("fail")
    client = TestClient(service.app)
    post(client)
    service.clock.advance(2)
    post(client)
    assert service.breaker.state == "open"
    service.clock.advance(5)
    service.model.set_mode("ok")
    probe = post(client)
    assert service.breaker.last_decision == "probe"
    assert probe.json()["answer"] == "no, the window is 30 days"
    assert probe.json()["circuit"] == "closed"


def test_flaky_model_retries_with_backoff_and_jitter():
    service.reset()
    service.model.set_mode("flaky")
    client = TestClient(service.app)
    response = post(client)
    body = response.json()
    assert body["attempts"] == 2
    assert body["delays"] == [0.25]
    assert body["answer"] == "no, the window is 30 days"


def test_failed_request_records_backoff_delays():
    service.reset()
    service.model.set_mode("fail")
    client = TestClient(service.app)
    body = post(client).json()
    assert body["attempts"] == 3
    assert body["delays"] == [0.25, 0.43]
    assert body["answer"] == "please try again shortly"
