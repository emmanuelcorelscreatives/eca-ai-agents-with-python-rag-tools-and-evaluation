from fastapi.testclient import TestClient

from pilot_api.app import app

client = TestClient(app)
QUESTION = "Can I get a refund after 45 days?"


def test_health_reports_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "refund-agent"}


def test_empty_question_is_rejected():
    response = client.post("/ask", json={"question": ""})
    assert response.status_code == 422


def test_typed_ask_returns_the_refund_window():
    response = client.post("/ask", json={"question": QUESTION})
    assert response.status_code == 200
    assert response.json() == {"answer": "no, the window is 30 days", "source": "refund-agent"}


def test_stream_yields_the_same_answer_in_chunks():
    with client.stream("POST", "/ask/stream", json={"question": QUESTION}) as response:
        assert response.status_code == 200
        chunks = [chunk for chunk in response.iter_text() if chunk]
    assert len(chunks) > 1
    assert "".join(chunks).strip() == "no, the window is 30 days"


def test_missing_question_is_rejected():
    response = client.post("/ask", json={})
    assert response.status_code == 422


def test_in_window_question_returns_yes():
    response = client.post("/ask", json={"question": "Can I get a refund within 30 days?"})
    assert response.status_code == 200
    assert response.json()["answer"] == "yes, within 30 days"
