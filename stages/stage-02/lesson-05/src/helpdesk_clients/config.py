"""Validated client settings: provider, pinned model, timeouts, retry budget and version pins."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Literal, Mapping

from pydantic import BaseModel, Field, SecretStr, ValidationError, model_validator

ROOT = Path(__file__).resolve().parents[2]
PINS_PATH = ROOT / "model_pins.json"

ProviderName = Literal["mock", "ollama", "openai_compatible"]

DEFAULT_BASE_URLS = {
    "mock": "",
    "ollama": "http://127.0.0.1:11434/v1",
    "openai_compatible": "https://api.openai.com/v1",
}


class ConfigError(ValueError):
    """The settings are invalid, so no request is sent."""


def load_pins(path: Path = PINS_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class ClientConfig(BaseModel):
    provider: ProviderName = "mock"
    model: str = Field(min_length=1)
    base_url: str = ""
    connect_timeout_s: float = Field(default=2.0, gt=0, le=30)
    read_timeout_s: float = Field(default=10.0, gt=0, le=120)
    max_attempts: int = Field(default=3, ge=1, le=5)
    backoff_base_s: float = Field(default=0.5, ge=0, le=10)
    backoff_cap_s: float = Field(default=4.0, ge=0, le=30)
    total_budget_s: float = Field(default=20.0, gt=0, le=300)
    api_key: SecretStr | None = None

    @model_validator(mode="after")
    def check_pin_and_url(self) -> "ClientConfig":
        pins = load_pins()["models"]
        if self.model.strip().lower() in {"latest", "default"} or self.model.endswith(":latest"):
            raise ValueError(f"model {self.model!r} is a moving tag; pin an exact version from model_pins.json")
        if self.model != pins[self.provider]:
            raise ValueError(
                f"model {self.model!r} is not the pinned {self.provider} model {pins[self.provider]!r}"
            )
        if not self.base_url:
            self.base_url = DEFAULT_BASE_URLS[self.provider]
        if self.base_url and not self.base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must start with http:// or https://")
        return self

    def safe_summary(self) -> str:
        key = "set (hidden)" if self.api_key else "not set"
        return (
            f"provider={self.provider} model={self.model} "
            f"connect={self.connect_timeout_s:g}s read={self.read_timeout_s:g}s "
            f"max_attempts={self.max_attempts} budget={self.total_budget_s:g}s api_key={key}"
        )


def load_config(environ: Mapping[str, str] | None = None, **overrides) -> ClientConfig:
    env = dict(os.environ if environ is None else environ)
    pins = load_pins()["models"]
    provider = str(overrides.pop("provider", None) or env.get("AGENT_PROVIDER", "mock")).strip().lower()
    data: dict = {"provider": provider}
    data["model"] = overrides.pop("model", None) or env.get("AGENT_MODEL") or pins.get(provider, "")
    for env_name, field in (
        ("AGENT_BASE_URL", "base_url"),
        ("AGENT_CONNECT_TIMEOUT", "connect_timeout_s"),
        ("AGENT_READ_TIMEOUT", "read_timeout_s"),
        ("AGENT_MAX_ATTEMPTS", "max_attempts"),
        ("AGENT_TOTAL_BUDGET", "total_budget_s"),
    ):
        if env.get(env_name):
            data[field] = env[env_name]
    if env.get("AGENT_API_KEY"):
        data["api_key"] = env["AGENT_API_KEY"]
    data.update({k: v for k, v in overrides.items() if v is not None})
    try:
        return ClientConfig(**data)
    except ValidationError as exc:
        problems = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'config'}: {e['msg'].removeprefix('Value error, ')}"
            for e in exc.errors()
        )
        raise ConfigError(problems) from None
