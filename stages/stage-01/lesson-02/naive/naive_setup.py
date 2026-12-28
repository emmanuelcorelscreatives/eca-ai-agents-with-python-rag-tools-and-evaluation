"""Naive setup: the pattern that breaks in production.

Everything the program needs is written straight into the source file:
the provider name, the model name, and the API key. Nothing is validated,
nothing has a timeout, and the key travels with the code.
"""

# Hardcoded secret: anyone who can read this file, or the Git history, has the key.
API_KEY = "sk-demo-REPLACE-ME-not-a-real-key"

# Hardcoded provider: switching to a local model means editing source code.
PROVIDER = "openai_compatible"
BASE_URL = "https://api.example-provider.com/v1"
MODEL = "example-chat-model"


def describe() -> str:
    return f"provider={PROVIDER} model={MODEL} base_url={BASE_URL} api_key={API_KEY}"


if __name__ == "__main__":
    print("NAIVE SETUP")
    print(describe())
    print("Problems: the key is in the source, the provider is fixed, and no timeout is set.")
