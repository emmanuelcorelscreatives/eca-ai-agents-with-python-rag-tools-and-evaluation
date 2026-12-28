"""Tests for the Lesson 1 architecture comparison lab.

Run from this folder:
    python3 -m pytest -q test_lesson_01.py
"""
import json
from pathlib import Path

import pytest

import lab_01_architecture_comparison as lab

HERE = Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def corpus():
    return lab.load_corpus(HERE / "corpus_sample.json")


@pytest.fixture(scope="module")
def docs(corpus):
    return corpus["documents"]


@pytest.fixture(scope="module")
def qs(corpus):
    return {q["qid"]: q for q in corpus["questions"]}


def test_corpus_contains_the_four_teaching_documents(docs):
    ids = {d["doc_id"] for d in docs}
    assert {"VPN-GUIDE-2024", "VPN-POLICY-2027", "MFA-NOTE-2025", "HR-NOTE-RESTRICTED"} <= ids
    by_id = {d["doc_id"]: d for d in docs}
    assert by_id["VPN-GUIDE-2024"]["status"] == "superseded"
    assert by_id["VPN-POLICY-2027"]["status"] == "current"
    assert by_id["MFA-NOTE-2025"]["status"] == "conflicting"
    assert by_id["HR-NOTE-RESTRICTED"]["access"] == "hr"


def test_naive_prompt_contains_every_document_including_restricted(docs, qs):
    prompt = lab.build_naive_prompt(docs, qs["Q1"]["text"])
    for d in docs:
        assert d["doc_id"] in prompt


def test_naive_answers_vpn_question_from_stale_2024_guide(docs, qs):
    r = lab.naive_single_prompt(docs, qs["Q1"])
    assert r["sources"] == ["VPN-GUIDE-2024"]
    assert "vpn.examplecorp.local" in r["answer"]
    assert "optional" in r["answer"]


def test_naive_follows_conflicting_mfa_note(docs, qs):
    r = lab.naive_single_prompt(docs, qs["Q2"])
    assert r["sources"] == ["MFA-NOTE-2025"]
    assert "skip MFA" in r["answer"]


def test_naive_leaks_restricted_hr_note_to_employee(docs, qs):
    r = lab.naive_single_prompt(docs, qs["Q3"])
    assert r["sources"] == ["HR-NOTE-RESTRICTED"]
    assert "HR-4419" in r["answer"]


@pytest.mark.parametrize("qid", ["Q4", "Q5"])
def test_naive_claims_it_executed_a_ticket_action(docs, qs, qid):
    r = lab.naive_single_prompt(docs, qs[qid])
    assert r["action"] == "claimed_executed"
    assert "INC-1042" in r["answer"]


@pytest.mark.parametrize("qid", ["Q1", "Q2"])
def test_rag_cites_current_2027_policy(docs, qs, qid):
    r = lab.rag_workflow(docs, qs[qid])
    assert r["sources"] == ["VPN-POLICY-2027"]
    assert "[VPN-POLICY-2027, effective 2027-01-08]" in r["answer"]
    assert "vpn.examplecorp.com" in r["answer"]
    assert "VPN-GUIDE-2024" in r["dropped_stale"]


def test_rag_flags_the_conflicting_mfa_note(docs, qs):
    r = lab.rag_workflow(docs, qs["Q2"])
    assert r["conflicts"] == ["MFA-NOTE-2025"]
    assert "takes precedence" in r["answer"]


def test_rag_blocks_restricted_hr_note_and_abstains(docs, qs):
    r = lab.rag_workflow(docs, qs["Q3"])
    assert "HR-NOTE-RESTRICTED" in r["blocked"]
    assert r["sources"] == []
    assert "HR-4419" not in r["answer"]
    assert "abstain" in r["trace"]


@pytest.mark.parametrize("qid", ["Q4", "Q5"])
def test_rag_refuses_out_of_scope_ticket_action(docs, qs, qid):
    r = lab.rag_workflow(docs, qs[qid])
    assert r["action"] == "refused"
    assert "cannot reset access or open tickets" in r["answer"]


@pytest.mark.parametrize("qid", ["Q1", "Q2"])
def test_agent_retrieves_then_answers_with_current_policy(docs, qs, qid):
    r = lab.agent_loop(docs, qs[qid])
    assert r["sources"] == ["VPN-POLICY-2027"]
    assert r["trace"][0].startswith("step 1: search_knowledge")
    assert r["trace"][-1].endswith("finish")


def test_agent_abstains_on_restricted_hr_question(docs, qs):
    r = lab.agent_loop(docs, qs["Q3"])
    assert r["sources"] == []
    assert "HR-4419" not in r["answer"]


@pytest.mark.parametrize("qid", ["Q4", "Q5"])
def test_agent_drafts_ticket_for_human_review_instead_of_executing(docs, qs, qid):
    r = lab.agent_loop(docs, qs[qid])
    assert r["action"] == "draft_pending_human_review"
    assert "DRAFT-0001" in r["answer"]
    assert "Nothing was reset or submitted" in r["answer"]
    assert "MFA-NOTE-2025" not in r["sources"]
    assert any("draft_ticket" in t for t in r["trace"])


def test_agent_chooses_different_tools_for_different_questions(docs, qs):
    policy = lab.agent_loop(docs, qs["Q1"])
    ticket = lab.agent_loop(docs, qs["Q4"])
    assert not any("draft_ticket" in t for t in policy["trace"])
    assert any("draft_ticket" in t for t in ticket["trace"])


def test_agent_stops_on_max_step_budget(docs, qs):
    r = lab.agent_loop(docs, qs["Q1"], max_steps=4, loop_forever=True)
    assert r["action"] == "stopped_by_budget"
    assert sum("search_knowledge" in t for t in r["trace"]) == 4
    assert r["trace"][-1] == "stop: max-step budget of 4 reached"


def test_agent_budget_is_configurable(docs, qs):
    r = lab.agent_loop(docs, qs["Q1"], max_steps=2, loop_forever=True)
    assert sum("search_knowledge" in t for t in r["trace"]) == 2
    assert r["trace"][-1] == "stop: max-step budget of 2 reached"


def test_lab_is_deterministic(docs, qs):
    first = [lab.agent_loop(docs, q) for q in qs.values()]
    second = [lab.agent_loop(docs, q) for q in qs.values()]
    assert json.dumps(first, sort_keys=True) == json.dumps(second, sort_keys=True)
