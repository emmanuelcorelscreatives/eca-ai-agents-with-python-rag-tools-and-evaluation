AI Agents with Python: RAG, Tools and Evaluation — Lesson 82: Release with Health Checks and a Smoke Test
Resource: smoke_staging.py
Purpose: Runnable example smoke client for a restricted staging service implementing the route and response contract in the script. It performs no ticket submission.

import json
import os
import sys
from urllib import error, request
from urllib.parse import quote, urlsplit

SOURCE_ID = "SYN-ACCESS-001"
DESTINATION = "staging-sink"


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


CLIENT = request.build_opener(NoRedirect)


def require(condition, stage):
    if not condition:
        raise RuntimeError(stage)
    print(f"PASS {stage}")


def call(base, path, token, stage, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = request.Request(base + path, data=data, headers=headers,
                          method="POST" if data is not None else "GET")
    try:
        with CLIENT.open(req, timeout=5) as response:
            if response.status != 200:
                raise RuntimeError(f"{stage}: HTTP {response.status}")
            result = json.load(response)
            if not isinstance(result, dict):
                raise RuntimeError(f"{stage}: response is not an object")
            return result
    except error.HTTPError as exc:
        raise RuntimeError(f"{stage}: HTTP {exc.code}") from None
    except (error.URLError, TimeoutError):
        raise RuntimeError(f"{stage}: connection or timeout failure") from None
    except (ValueError, UnicodeError):
        raise RuntimeError(f"{stage}: invalid JSON response") from None


def main():
    base = os.environ.get("STAGING_BASE_URL", "").rstrip("/")
    requester = os.environ.get("STAGING_REQUESTER_TOKEN", "")
    reviewer = os.environ.get("STAGING_REVIEWER_TOKEN", "")
    parsed = urlsplit(base)
    local = parsed.hostname in ("localhost", "127.0.0.1")
    require(bool(parsed.netloc) and parsed.path == "" and not parsed.query
            and not parsed.fragment and parsed.username is None
            and parsed.password is None
            and (parsed.scheme == "https" or (parsed.scheme == "http" and local)),
            "restricted base URL configured")
    require(bool(requester and reviewer and requester != reviewer),
            "distinct test credentials configured")

    live = call(base, "/health/live", requester, "liveness")
    require(live.get("status") == "alive", "liveness")
    ready = call(base, "/health/ready", requester, "readiness")
    require(ready.get("status") == "ready"
            and ready.get("environment") == "staging"
            and isinstance(ready.get("corpus_version"), str)
            and bool(ready["corpus_version"]), "readiness")

    answer = call(base, "/api/answers", requester, "answer",
                  {"question": "Under SYN-ACCESS-001, where does a test account request access?"})
    claims = answer.get("claims")
    require(answer.get("state") == "answered"
            and isinstance(claims, list) and len(claims) > 0
            and any(isinstance(c, dict)
                    and isinstance(c.get("text"), str) and c["text"].strip()
                    and isinstance(c.get("source_ids"), list)
                    and SOURCE_ID in c["source_ids"] for c in claims)
            and answer.get("model_calls") == 1
            and isinstance(answer.get("request_id"), str)
            and bool(answer["request_id"]), "answer, source and model-call report")
    print(f"TRACE request_id={answer['request_id']}")

    subject = "Synthetic access request"
    description = "Synthetic test account requests access through the synthetic portal."
    draft = call(base, "/api/drafts", requester, "draft creation",
                 {"subject": subject, "description": description,
                  "source_ids": [SOURCE_ID]})
    draft_id = draft.get("draft_id")
    require(isinstance(draft_id, str) and bool(draft_id), "draft creation")
    path = "/api/drafts/" + quote(draft_id, safe="")
    preview = call(base, path + "/preview", requester, "draft preview")
    digest = preview.get("payload_sha256")
    version = preview.get("version")
    require(preview.get("draft_id") == draft_id
            and preview.get("status") == "pending_review"
            and isinstance(version, int) and not isinstance(version, bool)
            and version > 0
            and preview.get("subject") == subject
            and preview.get("description") == description
            and preview.get("source_ids") == [SOURCE_ID]
            and preview.get("destination") == DESTINATION
            and isinstance(digest, str) and len(digest) == 64
            and all(ch in "0123456789abcdef" for ch in digest),
            "exact staging preview")

    approved = call(base, path + "/approve", reviewer, "approval",
                    {"version": version, "payload_sha256": digest,
                     "destination": DESTINATION})
    require(approved.get("draft_id") == draft_id
            and approved.get("version") == version
            and approved.get("status") == "approved"
            and approved.get("destination") == DESTINATION,
            "reviewer approval; no submission")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, KeyError, TypeError) as exc:
        label = str(exc) if isinstance(exc, RuntimeError) else "unexpected response shape"
        print(f"FAIL {label}", file=sys.stderr)
        sys.exit(1)


Verified course plan date: 2026-10-23