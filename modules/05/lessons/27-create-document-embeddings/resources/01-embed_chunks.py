AI Agents with Python: RAG, Tools and Evaluation — Lesson 27: Create Document Embeddings
Resource: embed_chunks.py
Purpose: Runnable synthetic-chunk example with token-aware request grouping, an offline simulated failure, optional live embedding, and per-chunk failure reporting.

import argparse
import hashlib
import json
import math
import os

import tiktoken
from openai import OpenAI, OpenAIError

MODEL = "text-embedding-3-small"
DIMENSIONS = 1536
ENCODING = "cl100k_base"
TOKEN_LIMIT = 8192
BATCH_SIZE = 32
REQUEST_TOKEN_BUDGET = 20_000
CONFIG_VERSION = "helpdesk-embed-v1"
PREPROCESSING = "crlf_to_lf_then_strip_v1"


def prepare_text(text):
    return text.replace("\r\n", "\n").strip()


def synthetic_chunks():
    return [
        {"chunk_id": "accounts-01", "source_version": "1", "text":
         "Reset your password through the account portal."},
        {"chunk_id": "equipment-01", "source_version": "1", "text":
         "Request a loaner laptop through the equipment form."},
        {"chunk_id": "empty-01", "source_version": "1", "text": "  "},
        {"chunk_id": "long-01", "source_version": "1", "text":
         "policy " * 9000},
    ]


def record_failure(failures, chunk_id, kind, status_code=None):
    item = {"chunk_id": chunk_id, "kind": kind}
    if status_code is not None:
        item["status_code"] = status_code
    failures.append(item)


def embed_chunks(chunks, client):
    tokenizer = tiktoken.get_encoding(ENCODING)
    eligible = []
    failures = []
    vectors = []
    prompt_tokens = 0
    seen_ids = set()

    for chunk in chunks:
        chunk_id = chunk["chunk_id"]
        if chunk_id in seen_ids:
            raise ValueError(f"Duplicate chunk ID: {chunk_id}")
        seen_ids.add(chunk_id)
        raw = chunk["text"]
        if not isinstance(raw, str):
            record_failure(failures, chunk_id, "invalid_text_type")
            continue
        text = prepare_text(raw)
        if not text:
            record_failure(failures, chunk_id, "empty_text")
            continue
        token_count = len(tokenizer.encode(text))
        if token_count > TOKEN_LIMIT:
            record_failure(failures, chunk_id, "input_limit")
            continue
        eligible.append({"chunk_id": chunk_id,
                         "source_version": chunk["source_version"],
                         "text": text, "tokens": token_count})

    def send(group):
        nonlocal prompt_tokens
        try:
            response = client.embeddings.create(
                model=MODEL,
                input=[item["text"] for item in group],
                encoding_format="float",
            )
        except OpenAIError as exc:
            status = getattr(exc, "status_code", None)
            for item in group:
                record_failure(failures, item["chunk_id"],
                               "embedding_request_failed", status)
            return

        by_index = {entry.index: entry for entry in response.data}
        valid = (
            response.model == MODEL
            and len(response.data) == len(group)
            and set(by_index) == set(range(len(group)))
            and all(len(entry.embedding) == DIMENSIONS
                    and all(math.isfinite(value) for value in entry.embedding)
                    for entry in response.data)
        )
        if not valid:
            for item in group:
                record_failure(failures, item["chunk_id"],
                               "invalid_embedding_response")
            return

        prompt_tokens += response.usage.prompt_tokens
        for index, item in enumerate(group):
            vectors.append({
                "chunk_id": item["chunk_id"],
                "source_version": item["source_version"],
                "text_sha256": hashlib.sha256(
                    item["text"].encode("utf-8")
                ).hexdigest(),
                "vector": by_index[index].embedding,
                "model": response.model,
                "dimensions": DIMENSIONS,
                "config_version": CONFIG_VERSION,
                "preprocessing": PREPROCESSING,
            })

    group = []
    group_tokens = 0
    for item in eligible:
        if group and (len(group) >= BATCH_SIZE or
                      group_tokens + item["tokens"] > REQUEST_TOKEN_BUDGET):
            send(group)
            group = []
            group_tokens = 0
        group.append(item)
        group_tokens += item["tokens"]
    if group:
        send(group)
    return vectors, failures, prompt_tokens


class SimulatedFailureClient:
    def __init__(self):
        self.embeddings = self

    def create(self, **kwargs):
        raise OpenAIError("simulated embedding failure")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--simulate", action="store_true")
    mode.add_argument("--live", action="store_true")
    args = parser.parse_args()

    if args.live:
        if not os.getenv("OPENAI_API_KEY"):
            raise SystemExit("Set OPENAI_API_KEY before --live")
        client = OpenAI()
    else:
        client = SimulatedFailureClient()

    vectors, failures, prompt_tokens = embed_chunks(synthetic_chunks(), client)
    print(json.dumps({
        "mode": "live" if args.live else "simulated_failure",
        "embedding_config": {
            "model": MODEL, "dimensions": DIMENSIONS,
            "config_version": CONFIG_VERSION,
            "preprocessing": PREPROCESSING,
            "tokenizer": ENCODING,
        },
        "embedded": len(vectors),
        "failed": len(failures),
        "prompt_tokens_from_accepted_responses": prompt_tokens,
        "accepted": [{"chunk_id": item["chunk_id"],
                      "dimensions": len(item["vector"])} for item in vectors],
        "failures": failures,
    }, indent=2))


if __name__ == "__main__":
    main()


Verified course plan date: 2026-10-23