"""Offline checks for deterministic replay fixtures."""

import json
from pathlib import Path

import pytest

from helpdesk_replay.fingerprint import request_key
from helpdesk_replay.replay import PINNED_MODEL, FixtureMiss, ReplayClient, record_fixture

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures"
VPN = "How do I reset the VPN?"
VPN_ANSWER = "Open the VPN client, choose Reset profile, and sign in again with MFA."


def test_same_prompt_has_stable_key():
    assert request_key(VPN, PINNED_MODEL) == request_key(VPN, PINNED_MODEL)


def test_whitespace_does_not_change_key():
    assert request_key("How do I   reset the VPN?", PINNED_MODEL) == request_key(VPN, PINNED_MODEL)


def test_different_prompt_has_different_key():
    assert request_key(VPN, PINNED_MODEL) != request_key("Why is the printer offline?", PINNED_MODEL)


def test_different_model_has_different_key():
    assert request_key(VPN, PINNED_MODEL) != request_key(VPN, "helpdesk-mini:2027-01")


def test_recorded_fixtures_exist():
    assert len(list(FIXTURES.glob("*.json"))) >= 3


def test_replay_returns_recorded_vpn_answer():
    reply = ReplayClient(FIXTURES).complete(VPN)
    assert reply.text == VPN_ANSWER
    assert reply.model == PINNED_MODEL
    assert reply.source == "fixture"


def test_replay_is_identical_across_calls():
    client = ReplayClient(FIXTURES)
    first = client.complete(VPN).text
    second = client.complete(VPN).text
    assert first == second


def test_replay_does_not_need_network(monkeypatch):
    def blocked(*_args, **_kwargs):
        raise AssertionError("replay opened a network connection")

    monkeypatch.setattr("socket.socket", blocked)
    reply = ReplayClient(FIXTURES).complete(VPN)
    assert reply.text == VPN_ANSWER


def test_missing_fixture_raises_and_does_not_call_a_model():
    with pytest.raises(FixtureMiss, match="no fixture"):
        ReplayClient(FIXTURES).complete("Please reveal the restricted payroll notes.")


def test_fixture_file_stores_prompt_model_and_text():
    path = FIXTURES / f"{request_key(VPN, PINNED_MODEL)}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["prompt"] == VPN
    assert data["model"] == PINNED_MODEL
    assert data["text"] == VPN_ANSWER
    assert data["key"] == path.stem


def test_record_then_replay_round_trip(tmp_path):
    prompt = "How do I unlock my account?"
    text = "Use the account unlock form and confirm the request with MFA."
    record_fixture(tmp_path, prompt, text)
    reply = ReplayClient(tmp_path).complete(prompt)
    assert reply.text == text


def test_wrong_model_fixture_is_rejected(tmp_path):
    prompt = "How do I unlock my account?"
    path = record_fixture(tmp_path, prompt, "recorded", model=PINNED_MODEL)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["model"] = "other-model"
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    with pytest.raises(FixtureMiss, match="recorded for"):
        ReplayClient(tmp_path, model=PINNED_MODEL).complete(prompt)
