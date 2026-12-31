"""Record one refund-agent run as OpenTelemetry GenAI spans."""

from __future__ import annotations

import json
from pathlib import Path

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.semconv._incubating.attributes import gen_ai_attributes as gen_ai
from opentelemetry.trace import SpanKind

from trace_lab.sanitize import sanitize_text

DATA = Path(__file__).resolve().parents[2] / "data" / "request.json"


def load_request() -> dict:
    return json.loads(DATA.read_text())


def _span_record(span, sanitize: bool) -> dict:
    attrs = {}
    for key, value in span.attributes.items():
        if isinstance(value, str) and sanitize:
            value = sanitize_text(value)
        attrs[key] = value
    parent = span.parent.span_id if span.parent is not None else None
    return {
        "name": span.name,
        "kind": span.kind.name,
        "trace_id": format(span.context.trace_id, "032x"),
        "span_id": format(span.context.span_id, "016x"),
        "parent_span_id": format(parent, "016x") if parent is not None else None,
        "attributes": attrs,
    }


def run_traced_agent(sanitize: bool = True) -> dict:
    request = load_request()
    exporter = InMemorySpanExporter()
    provider = TracerProvider(resource=Resource.create({"service.name": "refund-agent"}))
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    tracer = provider.get_tracer("trace_lab")

    with tracer.start_as_current_span("invoke_agent refund-agent", kind=SpanKind.INTERNAL) as agent:
        agent.set_attribute(gen_ai.GEN_AI_OPERATION_NAME, "invoke_agent")
        agent.set_attribute(gen_ai.GEN_AI_AGENT_NAME, "refund-agent")
        agent.set_attribute(gen_ai.GEN_AI_CONVERSATION_ID, request["conversation_id"])
        agent.set_attribute(gen_ai.GEN_AI_PROVIDER_NAME, "local-mock")

        with tracer.start_as_current_span("chat local-mock", kind=SpanKind.CLIENT) as chat:
            chat.set_attribute(gen_ai.GEN_AI_OPERATION_NAME, "chat")
            chat.set_attribute(gen_ai.GEN_AI_PROVIDER_NAME, "local-mock")
            chat.set_attribute(gen_ai.GEN_AI_REQUEST_MODEL, "local-mock-refund")
            chat.set_attribute(gen_ai.GEN_AI_INPUT_MESSAGES, request["user_message"])

        with tracer.start_as_current_span("execute_tool lookup_order", kind=SpanKind.INTERNAL) as lookup:
            lookup.set_attribute(gen_ai.GEN_AI_OPERATION_NAME, "execute_tool")
            lookup.set_attribute(gen_ai.GEN_AI_TOOL_NAME, "lookup_order")
            lookup.set_attribute(gen_ai.GEN_AI_TOOL_CALL_ARGUMENTS, json.dumps({"order_id": request["order_id"]}))
            lookup.set_attribute(gen_ai.GEN_AI_TOOL_CALL_RESULT, json.dumps({"status": "delivered", "days_since_delivery": 12}))

        with tracer.start_as_current_span("execute_tool check_refund_policy", kind=SpanKind.INTERNAL) as policy:
            policy.set_attribute(gen_ai.GEN_AI_OPERATION_NAME, "execute_tool")
            policy.set_attribute(gen_ai.GEN_AI_TOOL_NAME, "check_refund_policy")
            policy.set_attribute(
                gen_ai.GEN_AI_TOOL_CALL_ARGUMENTS,
                json.dumps({"order_id": request["order_id"], "days_since_delivery": 12}),
            )
            policy.set_attribute(gen_ai.GEN_AI_TOOL_CALL_RESULT, json.dumps({"eligible": True, "window_days": 30}))

    spans = [_span_record(span, sanitize=sanitize) for span in exporter.get_finished_spans()]
    provider.shutdown()
    return {
        "request": request,
        "sanitize": sanitize,
        "spans": spans,
    }


def naive_log(request: dict) -> str:
    return f"agent log: {request['user_message']}"


def sanitized_log(request: dict) -> str:
    return f"agent log: {sanitize_text(request['user_message'])}"
