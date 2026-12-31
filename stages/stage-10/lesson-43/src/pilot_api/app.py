"""FastAPI app with a health check, a typed ask route, and a streaming ask route."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from pilot_api.agent import answer, answer_words
from pilot_api.schemas import AskRequest, AskResponse, HealthResponse

app = FastAPI(title="Refund Agent Pilot")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="refund-agent")


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest) -> AskResponse:
    return AskResponse(answer=answer(body.question), source="refund-agent")


@app.post("/ask/stream")
def ask_stream(body: AskRequest) -> StreamingResponse:
    def chunks():
        for word in answer_words(body.question):
            yield word + " "

    return StreamingResponse(chunks(), media_type="text/plain")
