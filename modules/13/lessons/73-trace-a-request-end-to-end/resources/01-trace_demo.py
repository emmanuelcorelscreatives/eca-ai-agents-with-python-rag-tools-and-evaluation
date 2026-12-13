AI Agents with Python: RAG, Tools and Evaluation — Lesson 73: Trace a Request End to End
Resource: trace_demo.py
Purpose: Runnable Python standard-library demonstration of correlated ingestion, request stages, component versions, timings, and attempted versus uncalled tool outcomes.

import json
from contextlib import contextmanager
from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4


COMPONENTS = {
    "application": "demo-app-v1",
    "retriever": "stub-retriever-v1",
    "model": "stub-model-v1",
    "prompt": "demo-prompt-v2",
    "tool_dispatcher": "dry-run-dispatcher-v1",
}

BUILD_COMPONENTS = {
    "extractor": "stub-extractor-v1",
    "embedding_model": "stub-embedding-v1",
}


class IndexUnavailable(RuntimeError):
    pass


def record(event, **fields):
    print(json.dumps({
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **fields,
    }, sort_keys=True))


@contextmanager
def stage(request_id, index_build_id, name):
    started = perf_counter()
    try:
        yield
    except Exception as exc:
        record(
            "stage_end",
            request_id=request_id,
            index_build_id=index_build_id,
            stage=name,
            duration_ms=round((perf_counter() - started) * 1000, 3),
            outcome="error",
            error_type=type(exc).__name__,
        )
        raise
    else:
        record(
            "stage_end",
            request_id=request_id,
            index_build_id=index_build_id,
            stage=name,
            duration_ms=round((perf_counter() - started) * 1000, 3),
            outcome="ok",
        )


def build_index():
    index_build_id = str(uuid4())
    build_run_id = str(uuid4())
    # Stand-in metadata only: this function does not create an index.
    with stage(build_run_id, index_build_id, "ingestion"):
        document_count = len(("synthetic-policy", "synthetic-faq"))
    record(
        "index_published",
        request_id=build_run_id,
        index_build_id=index_build_id,
        document_count=document_count,
        components=BUILD_COMPONENTS.copy(),
    )
    return index_build_id


def handle_request(index_build_id, *, fail_retrieval=False):
    request_id = str(uuid4())
    record(
        "request_start",
        request_id=request_id,
        index_build_id=index_build_id,
        components=COMPONENTS.copy(),
    )
    try:
        with stage(request_id, index_build_id, "retrieval"):
            if fail_retrieval:
                raise IndexUnavailable()
            candidate_count = 2  # Synthetic stand-in; no search runs.

        with stage(request_id, index_build_id, "generation"):
            generation_state = "stub_complete"  # No model call runs.

        with stage(request_id, index_build_id, "action"):
            # Dry-run stand-in: no ticket is created or submitted.
            tool_outcome = "simulated_success"

        record(
            "tool_outcome",
            request_id=request_id,
            index_build_id=index_build_id,
            tool="prepare_ticket_draft",
            outcome=tool_outcome,
        )
        record(
            "request_end",
            request_id=request_id,
            index_build_id=index_build_id,
            outcome="completed",
        )
    except IndexUnavailable:
        record(
            "tool_outcome",
            request_id=request_id,
            index_build_id=index_build_id,
            tool="prepare_ticket_draft",
            outcome="not_called",
        )
        record(
            "request_end",
            request_id=request_id,
            index_build_id=index_build_id,
            outcome="error",
            error_type="IndexUnavailable",
        )


if __name__ == "__main__":
    active_index_build_id = build_index()
    handle_request(active_index_build_id)
    handle_request(active_index_build_id, fail_retrieval=True)


Verified course plan date: 2026-10-23