import httpx
import pytest

from helpdesk_clients.client import (
    ModelVersionMismatch,
    PermanentError,
    RetryBudgetExceeded,
    backoff_delay,
    build_client,
)
from helpdesk_clients.config import ConfigError, load_config
from helpdesk_clients.stub_server import StubServer

PROMPT = "How do I connect to the VPN?"


def run(provider="ollama", scenario="ok", **overrides):
    with StubServer(scenario) as stub:
        env = {"AGENT_API_KEY": "test-key"} if provider == "openai_compatible" else {}
        config = load_config(environ=env, provider=provider, base_url=stub.base_url, **overrides)
        try:
            return build_client(config).complete(PROMPT), stub.calls
        except Exception as exc:  # return the failure and the call count together
            return exc, stub.calls


def test_mock_client_is_deterministic():
    config = load_config(environ={}, provider="mock")
    first = build_client(config).complete(PROMPT)
    second = build_client(config).complete(PROMPT)
    assert first.text == second.text
    assert first.model == "mock-deterministic-2027"
    assert first.attempts == 1


def test_ollama_client_succeeds_first_time():
    reply, calls = run()
    assert reply.attempts == 1 and calls == 1
    assert reply.model == "helpdesk-mini:2027-01"


def test_cloud_client_uses_same_interface():
    reply, calls = run(provider="openai_compatible")
    assert reply.provider == "openai_compatible"
    assert reply.model == "helpdesk-cloud-2027-01"


def test_flaky_server_succeeds_on_third_attempt():
    reply, calls = run(scenario="flaky")
    assert reply.attempts == 3 and calls == 3


def test_rate_limit_is_retried():
    reply, calls = run(scenario="ratelimit")
    assert reply.attempts == 2 and calls == 2


def test_retries_are_bounded():
    result, calls = run(scenario="always503", max_attempts=3)
    assert isinstance(result, RetryBudgetExceeded)
    assert calls == 3


def test_slow_server_hits_read_timeout():
    result, calls = run(scenario="slow", read_timeout_s=1.0, max_attempts=2)
    assert isinstance(result, RetryBudgetExceeded)
    assert "timed out" in str(result)
    assert calls <= 2


def test_rejected_key_is_not_retried():
    result, calls = run(provider="openai_compatible", scenario="auth")
    assert isinstance(result, PermanentError)
    assert calls == 1


def test_changed_model_version_is_rejected():
    result, _ = run(scenario="latest")
    assert isinstance(result, ModelVersionMismatch)


def test_latest_tag_is_rejected_before_any_request():
    with pytest.raises(ConfigError, match="moving tag"):
        load_config(environ={}, provider="ollama", model="latest")


def test_unpinned_model_is_rejected():
    with pytest.raises(ConfigError, match="not the pinned"):
        load_config(environ={}, provider="ollama", model="helpdesk-mini:2027-06")


def test_backoff_grows_and_is_capped():
    config = load_config(environ={}, provider="mock")
    assert [backoff_delay(i, config, None) for i in (1, 2, 3, 4)] == [0.5, 1.0, 2.0, 4.0]
    assert backoff_delay(1, config, retry_after_s=1.0) == 1.0
    assert backoff_delay(1, config, retry_after_s=60.0) == 4.0


def test_api_key_is_never_printed():
    config = load_config(environ={"AGENT_API_KEY": "super-secret"}, provider="openai_compatible")
    assert "super-secret" not in config.safe_summary()
    assert "set (hidden)" in config.safe_summary()
