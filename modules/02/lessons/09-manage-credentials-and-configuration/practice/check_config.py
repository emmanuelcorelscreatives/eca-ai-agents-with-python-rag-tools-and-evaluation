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

