"""Configuration tests: defaults, the provider switch, validation and secret handling."""

from pathlib import Path

import pytest

from helpdesk_workspace.config import ConfigError, load_config


def test_default_provider_is_mock_and_offline():
    config = load_config(environ={}, env_file=None)
    assert config.provider == "mock"
    assert config.base_url == ""
    assert config.timeout_seconds == 30.0


def test_env_switches_provider_to_ollama_with_local_default_url():
    config = load_config(environ={"AGENT_PROVIDER": "ollama"}, env_file=None)
    assert config.provider == "ollama"
    assert config.base_url == "http://127.0.0.1:11434/v1"


def test_command_line_override_beats_environment():
    config = load_config(environ={"AGENT_PROVIDER": "ollama"}, env_file=None, provider_override="mock")
    assert config.provider == "mock"


def test_env_file_is_read_but_real_environment_wins(tmp_path: Path):
    env_file = tmp_path / ".env"
    env_file.write_text("AGENT_PROVIDER=ollama\nAGENT_MODEL=from-file\n", encoding="utf-8")
    assert load_config(environ={}, env_file=env_file).model == "from-file"
    assert load_config(environ={"AGENT_MODEL": "from-env"}, env_file=env_file).model == "from-env"


def test_unknown_provider_is_rejected():
    with pytest.raises(ConfigError, match="provider"):
        load_config(environ={"AGENT_PROVIDER": "magic"}, env_file=None)


@pytest.mark.parametrize("bad_timeout", ["0", "-5", "500", "soon"])
def test_invalid_timeout_is_rejected(bad_timeout):
    with pytest.raises(ConfigError, match="timeout_seconds"):
        load_config(environ={"AGENT_TIMEOUT_SECONDS": bad_timeout}, env_file=None)


def test_base_url_must_be_http():
    with pytest.raises(ConfigError, match="base_url"):
        load_config(environ={"AGENT_PROVIDER": "ollama", "AGENT_BASE_URL": "127.0.0.1:11434"}, env_file=None)


def test_openai_compatible_requires_key_from_environment():
    with pytest.raises(ConfigError, match="AGENT_API_KEY"):
        load_config(environ={"AGENT_PROVIDER": "openai_compatible"}, env_file=None)


def test_api_key_is_never_printed():
    config = load_config(
        environ={"AGENT_PROVIDER": "openai_compatible", "AGENT_API_KEY": "sk-test-secret-value"},
        env_file=None,
    )
    assert "sk-test-secret-value" not in repr(config)
    assert "sk-test-secret-value" not in config.safe_summary()
    assert "api_key=set (hidden)" in config.safe_summary()
