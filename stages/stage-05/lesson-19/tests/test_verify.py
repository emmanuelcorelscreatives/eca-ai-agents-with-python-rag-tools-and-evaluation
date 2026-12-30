from grounded.citations import check_answer, retrieved_context
from grounded.verify import candidate_cases, verify_citation


def context():
    return retrieved_context("contractor")


def test_supported_policy_span_is_supported():
    case = candidate_cases()["supported"]
    report = verify_citation(case["answer"], case["citation"], case["span"], context())
    assert report["status"] == "supported"
    assert report["reason"] == "citation supports the claim"


def test_lesson18_accepts_the_log_span_when_answer_equals_span():
    case = candidate_cases()["log-span"]
    report = check_answer(case["answer"], case["citation"], case["span"], context())
    assert report["status"] == "grounded"


def test_verifier_rejects_the_log_span():
    case = candidate_cases()["log-span"]
    report = verify_citation(case["answer"], case["citation"], case["span"], context())
    assert report["status"] == "rejected"
    assert report["reason"] == "cited span does not support the claim"
    assert report["structural_status"] == "grounded"


def test_lesson18_accepts_the_partial_loaner_span():
    case = candidate_cases()["partial-span"]
    report = check_answer(case["answer"], case["citation"], case["span"], context())
    assert report["status"] == "grounded"


def test_verifier_rejects_partial_span_that_drops_the_condition():
    case = candidate_cases()["partial-span"]
    report = verify_citation(case["answer"], case["citation"], case["span"], context())
    assert report["status"] == "rejected"
    assert "only after signing equipment forms" in " ".join(report["checks"])


def test_verifier_rejects_wifi_span():
    case = candidate_cases()["wifi-span"]
    report = verify_citation(case["answer"], case["citation"], case["span"], context())
    assert report["status"] == "rejected"
    assert report["reason"] == "cited span does not support the claim"


def test_verifier_keeps_lesson18_rejection_for_bad_offsets():
    report = verify_citation(
        "Temporary workers receive loaner laptops only after signing equipment forms.",
        "[laptop-loaner:0-20]",
        "Temporary workers receive loaner laptops only after signing equipment forms.",
        context(),
    )
    assert report["status"] == "rejected"
    assert report["structural_status"] == "rejected"


def test_partial_span_is_the_first_40_characters():
    text = context()[0]["text"]
    assert text[0:40] == "Temporary workers receive loaner laptops"
