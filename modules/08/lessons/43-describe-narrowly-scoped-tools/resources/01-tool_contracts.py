AI Agents with Python: RAG, Tools and Evaluation — Lesson 43: Describe Narrowly Scoped Tools
Resource: tool_contracts.py
Purpose: Runnable, local reference for the two model-facing input schemas, their application return types, and illustrative proposals.

from typing import Literal, TypedDict

# Function-tool declarations for the OpenAI Responses API.
# These declarations do not implement or execute either operation.
TOOLS = [
    {
        "type": "function",
        "name": "search_documents",
        "description": (
            "Search internal documents for passages visible to the authenticated "
            "user. Read-only. The application supplies access scope and the "
            "retrieval limit; do not propose paths, URLs, commands, or a user ID."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Question or keywords for finding relevant passages.",
                }
            },
            "required": ["query"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "draft_ticket",
        "description": (
            "Propose ticket fields for a reviewable preview only. Do not submit, "
            "approve, or change a ticket. Use reported facts and checked "
            "evidence; list unknown details under missing_information."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {
                    "type": "string",
                    "description": "Short statement of the reported issue.",
                },
                "description": {
                    "type": "string",
                    "description": "Known issue facts, without invented commitments.",
                },
                "source_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": (
                        "IDs from the authorized evidence bundle; the "
                        "application checks each ID."
                    ),
                },
                "missing_information": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": (
                        "Questions still needing answers; use an empty list "
                        "when none are missing."
                    ),
                },
            },
            "required": [
                "summary",
                "description",
                "source_ids",
                "missing_information",
            ],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

# Application return contracts, not model-generated input schemas.
class SearchMatch(TypedDict):
    chunk_id: str
    source_id: str
    title: str
    location: str
    text: str


class SearchResult(TypedDict):
    status: Literal["ok", "no_results", "denied"]
    matches: list[SearchMatch]


class DraftPreview(TypedDict):
    summary: str
    description: str
    source_ids: list[str]
    missing_information: list[str]


class DraftResult(TypedDict):
    status: Literal["draft_only", "needs_information"]
    preview: DraftPreview


# Illustrative proposals only: no search, drafting, or submission occurs here.
EXAMPLE_PROPOSALS = [
    {
        "name": "search_documents",
        "arguments": {"query": "How do I reset my account password?"},
    },
    {
        "name": "draft_ticket",
        "arguments": {
            "summary": "VPN connection drops after connecting",
            "description": "The requester reports that the VPN connects and then drops.",
            "source_ids": [],
            "missing_information": ["Which operating system is affected?"],
        },
    },
]

# From the directory containing this file, inspect the proposed input fields:
# python -c "from tool_contracts import TOOLS; print([(tool['name'], sorted(tool['parameters']['properties'])) for tool in TOOLS])"


Verified course plan date: 2026-10-23