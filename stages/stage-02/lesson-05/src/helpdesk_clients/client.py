"""One client interface over a mock, local Ollama and an OpenAI-compatible cloud API.

Every client exposes complete(prompt) -> ModelReply. Timeouts, bounded retries
with backoff, and the pinned model version are enforced in one place, so the
rest of the help-desk agent never depends on which provider answered.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable, Protocol

import httpx

from helpdesk_clients.config import ClientConfig

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class ModelReply:
    provider: str
    model: str
    text: str
    attempts: int
    elapsed_s: float


class ModelClientError(RuntimeError):
    """Base class for every client failure the agent can handle."""


class TransientError(ModelClientError):
    """A temporary failure: timeout, connection problem, 429 or 5xx. Retrying may help."""

    def __init__(self, message: str, retry_after_s: float | None = None) -> None:
        super().__init__(message)
        self.retry_after_s = retry_after_s


class PermanentError(ModelClientError):
    """A failure retrying cannot fix: bad request, rejected key, unknown model."""


class RetryBudgetExceeded(ModelClientError):
    """Every allowed attempt failed, or the total time budget ran out."""


class ModelVersionMismatch(ModelClientError):
    """The server answered with a different model than the pinned one."""


class ModelClient(Protocol):
    def complete(self, prompt: str) -> ModelReply: ...


def backoff_delay(attempt: int, config: ClientConfig, retry_after_s: float | None) -> float:
    """Exponential backoff: base, 2*base, 4*base ... never above the cap.

    If the server sent Retry-After, wait at least that long (still capped).
    """
    delay = min(config.backoff_cap_s, config.backoff_base_s * (2 ** (attempt - 1)))
    if retry_after_s is not None:
        delay = min(config.backoff_cap_s, max(delay, retry_after_s))
    return delay


def call_with_retries(
    send_once: Callable[[], tuple[str, str]],
    config: ClientConfig,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> ModelReply:
    """Run send_once until it succeeds, a permanent error occurs, or a limit is hit."""
    started = clock()
    last_error: Exception | None = None
    for attempt in range(1, config.max_attempts + 1):
        try:
            model, text = send_once()
        except PermanentError:
            raise
        except TransientError as exc:
            last_error = exc
            if attempt == config.max_attempts:
                break
            delay = backoff_delay(attempt, config, exc.retry_after_s)
            spent = clock() - started
            if spent + delay >= config.total_budget_s:
                raise RetryBudgetExceeded(
                    f"{config.provider}: time budget {config.total_budget_s:g}s would be exceeded "
                    f"after {attempt} attempt(s); last error: {exc}"
                ) from None
            sleep(delay)
            continue
        if model != config.model:
            raise ModelVersionMismatch(
                f"{config.provider}: pinned model {config.model!r} but the server answered as {model!r}"
            )
        return ModelReply(config.provider, model, text, attempt, round(clock() - started, 3))
    raise RetryBudgetExceeded(
        f"{config.provider}: gave up after {config.max_attempts} attempt(s); last error: {last_error}"
    ) from None


class MockClient:
    """Deterministic offline client. Same answer every time, no network, no cost."""

    def __init__(self, config: ClientConfig) -> None:
        self.config = config

    def complete(self, prompt: str) -> ModelReply:
        def send_once() -> tuple[str, str]:
            return self.config.model, (
                "MOCK ANSWER: use the current 2027 VPN policy and keep MFA on. "
                f"(prompt had {len(prompt.split())} words)"
            )

        return call_with_retries(send_once, self.config)


class HttpChatClient:
    """Calls any server with the OpenAI-compatible POST /chat/completions API.

    Local Ollama serves it at http://127.0.0.1:11434/v1 and hosted providers
    serve it too, so one class covers both. Only the base URL and key differ.
    """

    def __init__(self, config: ClientConfig, transport: httpx.BaseTransport | None = None,
                 sleep: Callable[[float], None] = time.sleep) -> None:
        self.config = config
        self.transport = transport
        self.sleep = sleep
        self.timeout = httpx.Timeout(
            connect=config.connect_timeout_s,
            read=config.read_timeout_s,
            write=config.read_timeout_s,
            pool=config.connect_timeout_s,
        )

    def _send_once(self, prompt: str) -> tuple[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key.get_secret_value()}"
        payload = {
            "model": self.config.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        }
        url = self.config.base_url.rstrip("/") + "/chat/completions"
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                response = client.post(url, json=payload, headers=headers)
        except httpx.TimeoutException:
            raise TransientError(
                f"{self.config.provider} timed out (connect {self.config.connect_timeout_s:g}s, "
                f"read {self.config.read_timeout_s:g}s)"
            ) from None
        except httpx.ConnectError:
            raise TransientError(f"cannot connect to {self.config.provider} at {self.config.base_url}") from None
        if response.status_code in RETRYABLE_STATUS:
            retry_after = response.headers.get("Retry-After")
            raise TransientError(
                f"{self.config.provider} returned HTTP {response.status_code}",
                retry_after_s=float(retry_after) if retry_after and retry_after.isdigit() else None,
            )
        if response.status_code >= 400:
            raise PermanentError(f"{self.config.provider} returned HTTP {response.status_code}; not retrying")
        try:
            data = response.json()
            text = data["choices"][0]["message"]["content"].strip()
            model = data.get("model", "")
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            raise PermanentError(f"{self.config.provider} returned an unexpected response shape") from None
        return model, text

    def complete(self, prompt: str) -> ModelReply:
        return call_with_retries(lambda: self._send_once(prompt), self.config, sleep=self.sleep)


def build_client(config: ClientConfig, transport: httpx.BaseTransport | None = None,
                 sleep: Callable[[float], None] = time.sleep) -> ModelClient:
    """Return the client named by the validated config. The caller uses only complete()."""
    if config.provider == "mock":
        return MockClient(config)
    return HttpChatClient(config, transport=transport, sleep=sleep)
