"""Provider tests that never touch the network and never cost money."""

import httpx
import pytest

from helpdesk_workspace.config import load_config
from helpdesk_workspace.providers import (
    ChatCompletionsProvider,
    MockProvider,
    ProviderError,
    build_provider,
)


def test_factory_returns_mock_by_default():
    assert isinstance(build_provider(load_config(environ={}, env_file=None)), MockProvider)


def test_factory_returns_http_client_for_ollama():
    config = load_config(environ={"AGENT_PROVIDER": "ollama"}, env_file=None)
    assert isinstance(build_provider(config), ChatCompletionsProvider)


def test_mock_provider_is_deterministic():
    provider = build_provider(load_config(environ={}, env_file=None))
    first = provider.complete("How do I connect to the company VPN?")
    second = provider.complete("How do I connect to the company VPN?")
    assert first == second
    assert first.provider == "mock"


def fake_server(request: httpx.Request) -> httpx.Response:
    assert request.url.path == "/v1/chat/completions"
    return httpx.Response(
        200,
        json={"model": "qwen2.5:0.5b", "choices": [{"message": {"content": " Use the 2027 policy. "}}]},
    )


def test_ollama_request_is_parsed_without_network():
    config = load_config(environ={"AGENT_PROVIDER": "ollama"}, env_file=None)
    provider = build_provider(config, transport=httpx.MockTransport(fake_server))
    reply = provider.complete("How do I connect to the company VPN?")
    assert reply.text == "Use the 2027 policy."
    assert reply.model == "qwen2.5:0.5b"


def test_api_key_is_sent_as_bearer_header_only_when_set():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["auth"] = request.headers.get("authorization")
        return fake_server(request)

    config = load_config(
        environ={"AGENT_PROVIDER": "openai_compatible", "AGENT_API_KEY": "sk-test-secret-value"},
        env_file=None,
    )
    build_provider(config, transport=httpx.MockTransport(handler)).complete("hi")
    assert seen["auth"] == "Bearer sk-test-secret-value"

    local = load_config(environ={"AGENT_PROVIDER": "ollama"}, env_file=None)
    build_provider(local, transport=httpx.MockTransport(handler)).complete("hi")
    assert seen["auth"] is None


def test_connection_refused_becomes_clear_provider_error():
    def refused(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    config = load_config(environ={"AGENT_PROVIDER": "ollama"}, env_file=None)
    with pytest.raises(ProviderError, match="cannot connect"):
        build_provider(config, transport=httpx.MockTransport(refused)).complete("hi")


def test_timeout_becomes_clear_provider_error():
    def slow(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("too slow", request=request)

    config = load_config(environ={"AGENT_PROVIDER": "ollama", "AGENT_TIMEOUT_SECONDS": "5"}, env_file=None)
    with pytest.raises(ProviderError, match="within 5s"):
        build_provider(config, transport=httpx.MockTransport(slow)).complete("hi")


def test_http_error_status_becomes_clear_provider_error():
    def unauthorized(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "bad key"})

    config = load_config(
        environ={"AGENT_PROVIDER": "openai_compatible", "AGENT_API_KEY": "sk-test"}, env_file=None
    )
    with pytest.raises(ProviderError, match="HTTP 401"):
        build_provider(config, transport=httpx.MockTransport(unauthorized)).complete("hi")
