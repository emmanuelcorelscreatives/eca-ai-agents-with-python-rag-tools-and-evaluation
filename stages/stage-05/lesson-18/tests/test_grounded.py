from grounded.citations import (
    check_answer,
    grounded_answer,
    retrieved_context,
    ungrounded_answer,
)
from grounded.rewrite import EXPECTED, multi_query


def test_retrieved_context_starts_with_the_loaner_rule():
    context = retrieved_context("contractor")
    assert context[0]["chunk_id"] == EXPECTED
    assert context[0]["text"] == "Temporary workers receive loaner laptops only after signing equipment forms."
    assert context[0]["chars"] == 76


def test_multi_query_still_puts_the_loaner_rule_first():
    _runs, fused = multi_query("contractor")
    assert fused[0]["chunk_id"] == EXPECTED


def test_ungrounded_answer_has_no_citation():
    record = ungrounded_answer()
    assert record["citation"] == "none"
    report = check_answer(record["answer"], record["citation"], record["span"], retrieved_context())
    assert report["status"] == "rejected"
    assert report["reason"] == "ungrounded answer, no citation"


def test_grounded_answer_cites_the_exact_loaner_span():
    record = grounded_answer()
    assert record["citation"] == "[laptop-loaner:0-76]"
    assert record["answer"] == record["span"]
    report = check_answer(record["answer"], record["citation"], record["span"], retrieved_context())
    assert report["status"] == "grounded"


def test_chunk_only_citation_is_rejected():
    report = check_answer(
        "Temporary workers receive loaner laptops only after signing equipment forms.",
        "[laptop-loaner]",
        "Temporary workers receive loaner laptops only after signing equipment forms.",
        retrieved_context(),
    )
    assert report["status"] == "rejected"
    assert report["reason"] == "chunk-level citation has no span offsets"


def test_wrong_chunk_span_does_not_support_the_answer():
    report = check_answer(
        "Temporary workers receive loaner laptops only after signing equipment forms.",
        "[laptop-request-log:0-69]",
        "Contractor requests for a spare computer are logged by the help desk.",
        retrieved_context(),
    )
    assert report["status"] == "rejected"
    assert report["reason"] == "answer is not supported by the cited span"


def test_bad_offsets_do_not_match_the_quoted_span():
    report = check_answer(
        "Temporary workers receive loaner laptops only after signing equipment forms.",
        "[laptop-loaner:0-20]",
        "Temporary workers receive loaner laptops only after signing equipment forms.",
        retrieved_context(),
    )
    assert report["status"] == "rejected"
    assert report["reason"] == "quoted span does not match the cited offsets"


def test_citation_to_a_chunk_outside_the_context_is_rejected():
    context = retrieved_context("contractor")
    ids = {row["chunk_id"] for row in context}
    assert "laptop-admin-stock" not in ids
    report = check_answer(
        "Administrators keep the loaner laptop stock list and approve equipment exceptions.",
        "[laptop-admin-stock:0-82]",
        "Administrators keep the loaner laptop stock list and approve equipment exceptions.",
        context,
    )
    assert report["status"] == "rejected"
    assert report["reason"] == "citation points at a chunk that was not retrieved"
