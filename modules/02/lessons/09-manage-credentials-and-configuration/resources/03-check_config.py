AI Agents with Python: RAG, Tools and Evaluation — Lesson 9: Manage Credentials and Configuration
Resource: check_config.py
Purpose: Check required settings without making an API request or printing values.

from config import ConfigurationError, load_settings


def main() -> None:
    try:
        settings = load_settings()
    except ConfigurationError as exc:
        print(f"Configuration error: {exc}")
        return

    print(
        f"Configuration ready: {settings.environment}; "
        "credential present: yes; model configured: yes"
    )


if __name__ == "__main__":
    main()

Local macOS/Linux check: APP_ENV=local python check_config.py
Local PowerShell check: $env:APP_ENV = 'local'; python check_config.py
The positive local check uses only the nonworking .env values OPENAI_API_KEY=not-a-real-key and HELPDESK_MODEL=demo-only. Neither check calls the API.

Verified course plan date: 2026-10-23