"""One small interface, three providers.

Every provider exposes the same method, complete(prompt) -> ProviderReply,
so the rest of the agent never knows which provider answered. Switching
providers is a configuration change, not a code change.
"""

from __future__ import annotations

from dataclasses import dataclass

import httpx

from helpdesk_workspace.config import ProviderConfig


@dataclass(frozen=True)
class ProviderReply:
    provider: str
    model: str
    text: str


class ProviderError(RuntimeError):
    """A provider could not be reached or returned an unusable answer."""


class MockProvider:
    """Deterministic offline provider. No network, no cost, same answer every run."""

    def __init__(self, config: ProviderConfig) -> None:
        self.config = config

    def complete(self, prompt: str) -> ProviderReply:
        text = (
            "MOCK ANSWER: connect with the current 2027 VPN policy and keep MFA on. "
            f"(prompt had {len(prompt.split())} words)"
        )
        return ProviderReply("mock", "mock-deterministic", text)


class ChatCompletionsProvider:
    """Calls any server that speaks the OpenAI-compatible /chat/completions API.

    Local Ollama serves that API at http://127.0.0.1:11434/v1, and hosted
    providers serve it too, so one client covers both.
    """

    def __init__(self, config: ProviderConfig, transport: httpx.BaseTransport | None = None) -> None:
        self.config = config
        self.transport = transport

    def complete(self, prompt: str) -> ProviderReply:
        headers = {"Content-Type": "application/json"}
        if self.config.secret_value():
            headers["Authorization"] = f"Bearer {self.config.secret_value()}"
        payload = {
            "model": self.config.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        }
        url = self.config.base_url.rstrip("/") + "/chat/completions"
        try:
            with httpx.Client(timeout=self.config.timeout_seconds, transport=self.transport) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
        except httpx.TimeoutException:
            raise ProviderError(
                f"{self.config.provider} did not answer within {self.config.timeout_seconds:g}s"
            ) from None
        except httpx.ConnectError:
            raise ProviderError(
                f"cannot connect to {self.config.provider} at {self.config.base_url}; "
                "is the local server running?"
            ) from None
        except httpx.HTTPStatusError as exc:
            raise ProviderError(
                f"{self.config.provider} returned HTTP {exc.response.status_code}"
            ) from None
        data = response.json()
        try:
            text = data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError, AttributeError):
            raise ProviderError(f"{self.config.provider} returned an unexpected response shape") from None
        return ProviderReply(self.config.provider, data.get("model", self.config.model), text)


def build_provider(config: ProviderConfig, transport: httpx.BaseTransport | None = None):
    """Return the provider named in the validated config."""
    if config.provider == "mock":
        return MockProvider(config)
    return ChatCompletionsProvider(config, transport=transport)
