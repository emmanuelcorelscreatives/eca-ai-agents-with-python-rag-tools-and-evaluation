"""FastAPI application exposing /health, /mcp (JSON-RPC 2.0), and /helpdesk/ask."""
from fastapi import FastAPI
from pydantic import BaseModel, Field
from capstone_helpdesk.agent import HelpDeskAgent
from capstone_helpdesk.mcp_server import MCPServer


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3)


class AskResponse(BaseModel):
    answer: str
    citations: list[str]
    tool_calls: list[str]
    ticket_id: str | None


def create_app() -> FastAPI:
    app = FastAPI(title="Capstone Help-Desk Agent", version="2027.1")
    mcp = MCPServer()
    agent = HelpDeskAgent(mcp)

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "components": ["hybrid_rag", "mcp_server", "helpdesk_agent"]}

    @app.post("/mcp")
    def mcp_rpc(payload: dict) -> dict:
        return mcp.handle_rpc(payload)

    @app.post("/helpdesk/ask", response_model=AskResponse)
    def ask(req: AskRequest) -> AskResponse:
        res = agent.handle(req.question)
        return AskResponse(
            answer=res.answer,
            citations=res.citations,
            tool_calls=res.tool_calls,
            ticket_id=res.ticket_id,
        )

    return app


app = create_app()
