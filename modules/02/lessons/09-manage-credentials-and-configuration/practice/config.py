import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


class ConfigurationError(Exception):
    pass


@dataclass(frozen=True, repr=False)
class Settings:
    environment: str
    api_key: str
    model: str


def load_settings() -> Settings:
    environment = os.getenv("APP_ENV")
    if environment not in {"local", "deployment"}:
        raise ConfigurationError("APP_ENV must be 'local' or 'deployment'")

    if environment == "local":
        load_dotenv(
            dotenv_path=Path(__file__).resolve().parent / ".env",
            override=False,
        )

    api_key = os.getenv("OPENAI_API_KEY")
    model = (os.getenv("HELPDESK_MODEL") or "").strip()

    if not api_key or not api_key.strip():
        raise ConfigurationError("Missing required setting: OPENAI_API_KEY")
    if not model:
        raise ConfigurationError("Missing required setting: HELPDESK_MODEL")

    return Settings(environment=environment, api_key=api_key, model=model)

