from retrieval_metrics.metrics import context_precision, recall_at_k, reciprocal_rank
from retrieval_metrics.report import evaluate
from retrieval_metrics.retrievers import lexical_rank, naive_rank


def test_naive_password_misses_the_relevant_document():
    ranked = naive_rank("reset forgotten password")
    assert ranked[:3] == ["invoice-copy", "vpn-access", "refund-policy"]
    assert recall_at_k(ranked, ["reset-password"], 3) == 0.0


def test_lexical_password_ranks_the_relevant_document_first():
    ranked = lexical_rank("reset forgotten password")
    assert ranked[0] == "reset-password"
    assert reciprocal_rank(ranked, ["reset-password"]) == 1.0


def test_context_precision_rewards_an_early_relevant_hit():
    early = context_precision(["reset-password", "invoice-copy", "vpn-access"], ["reset-password"], 3)
    late = context_precision(["invoice-copy", "vpn-access", "reset-password"], ["reset-password"], 3)
    assert early == 1.0
    assert abs(late - (1 / 3)) < 1e-9


def test_lexical_report_beats_naive_report():
    naive = evaluate("naive")["mean"]
    lexical = evaluate("lexical")["mean"]
    assert lexical["recall_at_k"] > naive["recall_at_k"]
    assert lexical["mrr"] > naive["mrr"]
    assert lexical["context_precision"] > naive["context_precision"]
    assert lexical["context_recall"] > naive["context_recall"]


def test_golden_dataset_has_four_labeled_queries():
    report = evaluate("lexical")
    assert len(report["cases"]) == 4
    assert report["k"] == 3
