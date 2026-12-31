"""OpenTelemetry tracing for the capstone help-desk agent with PII-scrubbed span attributes."""
import re
from typing import Any
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def scrub_pii(text: str) -> str:
    return EMAIL_RE.sub("[REDACTED_EMAIL]", text)


def build_tracer() -> tuple[Any, InMemorySpanExporter]:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    return provider.get_tracer("capstone.helpdesk"), exporter


def run_traced_request(question: str, order_id: str | None = None) -> dict[str, Any]:
    tracer, exporter = build_tracer()
    safe_q = scrub_pii(question)
    with tracer.start_as_current_span("helpdesk.request") as root:
        root.set_attribute("helpdesk.question", safe_q)
        root.set_attribute("helpdesk.order_id", order_id or "none")
        with tracer.start_as_current_span("guard.input") as g_in:
            blocked = "ignore previous instructions" in question.lower() or "bypass approval" in question.lower()
            g_in.set_attribute("guard.blocked", blocked)
        if blocked:
            answer = "Request blocked by security guard."
            citations: list[str] = []
            ticket_action = "blocked"
        else:
            with tracer.start_as_current_span("mcp.search_kb") as kb:
                citations = ["POL-204", "POL-101"] if ("broken" in question.lower() or "damaged" in question.lower()) else ["POL-101"]
                kb.set_attribute("rag.citations", ",".join(citations))
            with tracer.start_as_current_span("hitl.check") as hitl:
                needs_approval = "POL-204" in citations
                ticket_action = "awaiting_approval" if needs_approval else "not_required"
                hitl.set_attribute("hitl.status", ticket_action)
            answer = (
                f"Policy [{citations[0]}]: Verified {order_id or 'policy'}; status={ticket_action}."
            )
        with tracer.start_as_current_span("guard.output") as g_out:
            safe_ans = scrub_pii(answer)
            g_out.set_attribute("output.redacted", safe_ans != answer)

    spans = [
        {"name": s.name, "attributes": dict(s.attributes or {})}
        for s in exporter.get_finished_spans()
    ]
    return {
        "answer": safe_ans,
        "citations": citations,
        "ticket_action": ticket_action,
        "spans": spans,
    }
