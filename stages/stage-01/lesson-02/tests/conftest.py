"""Keep every test offline and independent of the developer's own environment."""

import pytest

AGENT_VARS = [
    "AGENT_PROVIDER",
    "AGENT_MODEL",
    "AGENT_BASE_URL",
    "AGENT_TIMEOUT_SECONDS",
    "AGENT_API_KEY",
]


@pytest.fixture(autouse=True)
def clean_agent_env(monkeypatch):
    for name in AGENT_VARS:
        monkeypatch.delenv(name, raising=False)
