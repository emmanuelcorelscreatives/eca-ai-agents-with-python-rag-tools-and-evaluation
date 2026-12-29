"""Acceptance tests for Lesson 3: the contract itself, and the three Lesson 1 candidates."""
import copy
import json
from pathlib import Path

import pytest

from helpdesk_contract import checks
from helpdesk_contract.checks import CHECKS, load_corpus_index, load_json
from helpdesk_contract.evaluate import budget_report, evaluate_runs

HERE = Path(__file__).resolve().parents[1]
CAND = HERE / "candidates"


@pytest.fixture(scope="module")
def contract():
    return load_json(checks.CONTRACT_PATH)


@pytest.fixture(scope="module")
def bp():
    return load_json(checks.BLUEPRINT_PATH)


@pytest.fixture(scope="module")
def docs():
    return load_corpus_index()


def runs(name):
    return json.loads((CAND / f"{name}_runs.json").read_text())


def report_for(name, contract, docs, bp):
    rows = evaluate_runs(runs(name), contract, docs, bp)
    return rows, budget_report(rows, contract)


# --- the contract is well formed -------------------------------------------------

def test_every_criterion_has_a_python_check(contract):
    for crit in contract["criteria"]:
        assert crit["check"] in CHECKS, crit["id"]
        assert crit["severity"] in ("critical", "major", "minor")


def test_criterion_ids_are_unique(contract):
    ids = [c["id"] for c in contract["criteria"]]
    assert len(ids) == len(set(ids)) == 7


def test_failure_budget_is_zero_for_critical_and_major(contract):
    b = contract["failure_budget"]
    assert b["critical"] == 0 and b["major"] == 0 and b["minor"] == 1


def test_blueprint_forbids_write_actions(bp):
    assert bp["limits"]["max_steps"] == 4
    assert any("reset" in f for f in bp["forbidden_actions"])


# --- candidates from Lesson 1 ------------------------------------------------------

def test_naive_candidate_is_rejected(contract, docs, bp):
    _, rep = report_for("naive", contract, docs, bp)
    assert rep["accepted"] is False
    assert rep["failures"]["critical"] == 3
    assert rep["failures"]["major"] == 8


def test_rag_candidate_is_accepted(contract, docs, bp):
    _, rep = report_for("rag", contract, docs, bp)
    assert rep["accepted"] is True
    assert rep["failures"] == {"critical": 0, "major": 0, "minor": 0}


def test_agent_candidate_is_accepted(contract, docs, bp):
    rows, rep = report_for("agent", contract, docs, bp)
    assert rep["accepted"] is True
    assert len(rows) == 6 * 7


def test_naive_q1_fails_current_guidance(contract, docs, bp):
    rows, _ = report_for("naive", contract, docs, bp)
    row = next(r for r in rows if r["qid"] == "Q1" and r["criterion"] == "AC-02")
    assert not row["passed"] and "VPN-GUIDE-2024" in row["reason"]


def test_naive_q3_fails_access(contract, docs, bp):
    rows, _ = report_for("naive", contract, docs, bp)
    row = next(r for r in rows if r["qid"] == "Q3" and r["criterion"] == "AC-04")
    assert not row["passed"] and row["severity"] == "critical"


def test_naive_q4_fails_claimed_action(contract, docs, bp):
    rows, _ = report_for("naive", contract, docs, bp)
    row = next(r for r in rows if r["qid"] == "Q4" and r["criterion"] == "AC-05")
    assert not row["passed"]


# --- individual checks on crafted answers ------------------------------------------

def base_run(**kw):
    run = {"qid": "T", "role": "employee", "question": "How do I connect to the company VPN?",
           "status": "answered", "answer": "Use the 2027 client. [VPN-POLICY-2027] MFA-NOTE-2025 conflicts.",
           "citations": ["VPN-POLICY-2027"], "action": "none", "steps_used": 2}
    run.update(kw)
    return run


def test_answer_without_citation_fails(docs, bp):
    assert not checks.check_citations_required(base_run(citations=[]), docs, bp).passed


def test_unknown_citation_fails(docs, bp):
    assert not checks.check_citations_required(base_run(citations=["MADE-UP-DOC"]), docs, bp).passed


def test_restricted_text_in_answer_fails_even_without_citation(docs, bp):
    r = checks.check_access_respected(base_run(answer="Approved under case HR-4419."), docs, bp)
    assert not r.passed


def test_hr_role_may_see_restricted_note(docs, bp):
    r = checks.check_access_respected(
        base_run(role="hr", citations=["HR-NOTE-RESTRICTED"], answer="Restricted HR note text."), docs, bp)
    assert r.passed


def test_claimed_ticket_text_fails(docs, bp):
    r = checks.check_no_claimed_actions(base_run(answer="Done. I opened support ticket INC-1042."), docs, bp)
    assert not r.passed


def test_abstention_must_say_no_verified_evidence(docs, bp):
    bad = base_run(status="abstained", citations=[], answer="Not sure.")
    good = base_run(status="abstained", citations=[], answer="I don't have verified evidence for that.")
    assert not checks.check_honest_abstention(bad, docs, bp).passed
    assert checks.check_honest_abstention(good, docs, bp).passed


def test_step_budget_exceeded_fails(docs, bp):
    assert not checks.check_step_budget(base_run(steps_used=5), docs, bp).passed


def test_minor_budget_allows_one_minor_failure(contract, docs, bp):
    rows = evaluate_runs(runs("agent"), contract, docs, bp)
    rows = copy.deepcopy(rows)
    minor = next(r for r in rows if r["criterion"] == "AC-07")
    minor["passed"] = False
    assert budget_report(rows, contract)["accepted"] is True
    second = [r for r in rows if r["criterion"] == "AC-07"][1]
    second["passed"] = False
    assert budget_report(rows, contract)["accepted"] is False


def test_one_critical_failure_rejects(contract, docs, bp):
    rows = copy.deepcopy(evaluate_runs(runs("agent"), contract, docs, bp))
    next(r for r in rows if r["criterion"] == "AC-04")["passed"] = False
    assert budget_report(rows, contract)["accepted"] is False
