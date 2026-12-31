"""Call the pilot service in process and print health, validation, ask, and stream results."""

from __future__ import annotations

import warnings
warnings.filterwarnings("ignore")

import argparse

from fastapi.testclient import TestClient

from pilot_api.app import app

client = TestClient(app)
QUESTION = "Can I get a refund after 45 days?"


def show_health() -> None:
    response = client.get("/health")
    print("GET /health")
    print("STATUS:", response.status_code)
    print("BODY:", response.json())


def show_invalid() -> None:
    response = client.post("/ask", json={"question": ""})
    print("POST /ask")
    print("QUESTION: empty")
    print("STATUS:", response.status_code)
    detail = response.json()["detail"][0]
    print("ERROR TYPE:", detail["type"])
    print("ERROR MESSAGE:", detail["msg"])


def show_ask() -> None:
    response = client.post("/ask", json={"question": QUESTION})
    body = response.json()
    print("POST /ask")
    print("QUESTION:", QUESTION)
    print("STATUS:", response.status_code)
    print("ANSWER:", body["answer"])
    print("SOURCE:", body["source"])


def show_stream() -> None:
    print("POST /ask/stream")
    print("QUESTION:", QUESTION)
    chunks = []
    with client.stream("POST", "/ask/stream", json={"question": QUESTION}) as response:
        print("STATUS:", response.status_code)
        print("CONTENT TYPE:", response.headers["content-type"])
        for index, chunk in enumerate(response.iter_text(), start=1):
            if chunk == "":
                continue
            chunks.append(chunk)
            print(f"CHUNK {index}: {chunk.rstrip()}")
    print("STREAMED:", "".join(chunks).strip())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=["health", "invalid", "ask", "stream"], required=True)
    args = parser.parse_args()
    {
        "health": show_health,
        "invalid": show_invalid,
        "ask": show_ask,
        "stream": show_stream,
    }[args.case]()


if __name__ == "__main__":
    main()
