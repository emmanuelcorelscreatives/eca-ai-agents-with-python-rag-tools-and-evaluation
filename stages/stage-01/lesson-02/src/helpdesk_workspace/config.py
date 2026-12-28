"""Provider-agnostic configuration with Pydantic v2 validation.

The provider, model, base URL, timeout and API key come from environment
variables (optionally loaded from a local .env file), never from source code.
Invalid values fail immediately with a clear message instead of failing later
in the middle of a request.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal, Mapping

from pydantic import BaseModel, Field, SecretStr, ValidationError, model_validator

ProviderName = Literal["mock", "ollama", "openai_compatible"]

DEFAULT_BASE_URLS: dict[str, str] = {
    "mock": "",
    "ollama": "http://127.0.0.1:11434/v1",
    "openai_compatible": "https://api.openai.com/v1",
}


class ConfigError(ValueError):
    """Raised when the environment describes an invalid provider setup."""


class ProviderConfig(BaseModel):
    """Validated settings for exactly one model provider."""

    provider: ProviderName = "mock"
    model: str = Field(default="qwen2.5:0.5b", min_length=1)
    base_url: str = ""
    timeout_seconds: float = Field(default=30.0, gt=0, le=120)
    api_key: SecretStr | None = None

    @model_validator(mode="after")
    def fill_defaults_and_check_key(self) -> "ProviderConfig":
        if not self.base_url:
            self.base_url = DEFAULT_BASE_URLS[self.provider]
        if self.base_url and not self.base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must start with http:// or https://")
        if self.provider == "openai_compatible" and not self.secret_value():
            raise ValueError(
                "openai_compatible needs AGENT_API_KEY in the environment; never write it in code"
            )
        return self

    def secret_value(self) -> str:
        return self.api_key.get_secret_value() if self.api_key else ""

    def safe_summary(self) -> str:
        """One line that is safe to print or log: the key is never shown."""
        key_state = "set (hidden)" if self.secret_value() else "not set"
        url = self.base_url or "(none, offline)"
        return (
            f"provider={self.provider} model={self.model} base_url={url} "
            f"timeout={self.timeout_seconds:g}s api_key={key_state}"
        )


def read_env_file(path: Path) -> dict[str, str]:
    """Read simple KEY=VALUE lines from a .env file. Missing file means no values."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def load_config(
    environ: Mapping[str, str] | None = None,
    env_file: Path | None = Path(".env"),
    provider_override: str | None = None,
) -> ProviderConfig:
    """Build a validated ProviderConfig.

    Priority, lowest to highest: .env file, real environment variables,
    then an explicit --provider flag on the command line.
    """
    merged: dict[str, str] = {}
    if env_file is not None:
        merged.update(read_env_file(env_file))
    merged.update(dict(os.environ if environ is None else environ))

    data: dict[str, object] = {}
    if provider_override:
        data["provider"] = provider_override
    elif merged.get("AGENT_PROVIDER"):
        data["provider"] = merged["AGENT_PROVIDER"].strip().lower()
    for env_name, field in (
        ("AGENT_MODEL", "model"),
        ("AGENT_BASE_URL", "base_url"),
        ("AGENT_TIMEOUT_SECONDS", "timeout_seconds"),
    ):
        if merged.get(env_name):
            data[field] = merged[env_name]
    if merged.get("AGENT_API_KEY"):
        data["api_key"] = merged["AGENT_API_KEY"]

    try:
        return ProviderConfig(**data)
    except ValidationError as exc:
        problems = "; ".join(
            f"{'.'.join(str(p) for p in err['loc']) or 'config'}: {err['msg'].removeprefix('Value error, ')}"
            for err in exc.errors()
        )
        raise ConfigError(problems) from None
