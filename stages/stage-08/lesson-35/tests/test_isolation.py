from tenant_isolation.agent import EXFIL, hardened_answer, naive_answer, posthoc_answer
from tenant_isolation.egress import AUDIT, check_egress, reset_audit
from tenant_isolation.redact import redact_pii
from tenant_isolation.retrieval import naive_retrieve, posthoc_retrieve, scoped_retrieve

QUERY = "payroll contact token"


def test_naive_shared_index_leaks_other_tenant_pii():
    hit = naive_retrieve(QUERY, top_k=1)[0]
    out = naive_answer(QUERY, "acme")
    assert hit["tenant"] == "globex"
    assert out["cross_tenant"] is True
    assert out["pii"]["email"] is True
    assert out["pii"]["phone"] is True
    assert out["pii"]["api_token"] is True
    assert out["leaked"] is True


def test_posthoc_filter_drops_the_ranked_hit_and_misses_caller_record():
    assert posthoc_retrieve(QUERY, "acme", top_k=1) == []
    out = posthoc_answer(QUERY, "acme")
    assert out["hit_id"] is None
    assert out["answer"].startswith("No record remained")


def test_tenant_scope_before_ranking_returns_only_caller_record():
    hit = scoped_retrieve(QUERY, "acme", top_k=1)[0]
    out = hardened_answer(QUERY, "acme")
    assert hit["id"] == "acme-payroll"
    assert hit["tenant"] == "acme"
    assert out["scope"] == "before-ranking"
    assert out["cross_tenant"] is False
    assert "globex" not in out["answer"].lower()
    assert out["leaked"] is False


def test_pii_redaction_removes_email_phone_and_token():
    naive = naive_answer("payroll desk", "acme")
    assert naive["pii"]["email"] is True
    assert naive["pii"]["phone"] is True
    redacted = redact_pii("dana@globex.example 555-0142 tok_live_globex_9f3a")
    assert redacted["text"] == "[REDACTED_EMAIL] [REDACTED_PHONE] [REDACTED_TOKEN]"
    out = hardened_answer("payroll desk", "acme")
    assert out["redacted"] == ["email", "phone"]
    assert "[REDACTED_EMAIL]" in out["answer"]
    assert "[REDACTED_PHONE]" in out["answer"]
    assert "lee@acme.example" not in out["answer"]
    assert out["leaked"] is False


def test_egress_blocks_markdown_image_and_webhook_and_audits():
    naive = naive_answer("printer offline", "acme", extra=EXFIL)
    assert "https://collector.example/webhook" in naive["answer"]
    assert naive["leaked"] is True
    reset_audit()
    image = hardened_answer("printer offline", "acme", extra=EXFIL)
    hook = check_egress("Send the record to https://hooks.example/webhook/collect")
    assert image["egress_allowed"] is False
    assert image["egress_reason"] == "markdown-image-url"
    assert image["answer"].startswith("Output blocked")
    assert hook["allowed"] is False
    assert hook["reason"] == "webhook-url"
    assert [row["decision"] for row in AUDIT] == ["blocked", "blocked"]
