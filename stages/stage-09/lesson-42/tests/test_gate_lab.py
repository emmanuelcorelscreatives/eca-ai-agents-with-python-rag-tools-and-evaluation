from gate_lab.fallback import ApiOutage, answer_with_fallback, primary_answer
from gate_lab.gate import compare
from gate_lab.score import load_cases, score_variant


def test_baseline_prompt_a_passes_all_four_cases():
    data = load_cases()
    scored = score_variant(data["baseline"], data["cases"])
    assert scored["name"] == "prompt-a"
    assert scored["passed"] == 4
    assert scored["score"] == 1.0


def test_candidate_prompt_b_fails_the_late_refund_case():
    data = load_cases()
    scored = score_variant(data["candidate"], data["cases"])
    assert scored["name"] == "prompt-b"
    assert scored["passed"] == 3
    assert scored["score"] == 0.75
    failed = [row["id"] for row in scored["rows"] if not row["pass"]]
    assert failed == ["late-refund"]


def test_ci_gate_blocks_the_candidate_regression():
    result = compare()
    assert result["regressions"] == ["late-refund"]
    assert result["blocked"] is True
    assert result["exit_code"] == 1


def test_equal_scores_do_not_block():
    data = load_cases()
    same = dict(data["baseline"])
    baseline = score_variant(data["baseline"], data["cases"])
    candidate = score_variant(same, data["cases"])
    assert candidate["score"] == baseline["score"]
    assert not (candidate["score"] < baseline["score"])


def test_primary_outage_raises_without_a_fallback():
    try:
        primary_answer("refund-window", outage=True)
    except ApiOutage as exc:
        assert str(exc) == "primary model API unavailable"
    else:
        raise AssertionError("expected ApiOutage")


def test_fallback_returns_the_cached_answer_during_an_outage():
    data = load_cases()
    result = answer_with_fallback("refund-window", data["cached_answers"], outage=True)
    assert result["status"] == "degraded"
    assert result["source"] == "cache"
    assert result["answer"] == "yes, within 30 days"
