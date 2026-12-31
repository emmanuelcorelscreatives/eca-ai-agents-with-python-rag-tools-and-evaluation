"""FastAPI service exposing /ask and /approve/{thread_id} over the LangGraph HITL agent."""
from fastapi import FastAPI
from pydantic import BaseModel, Field
from capstone_hitl.graph import build_helpdesk_graph, resume_approval
from capstone_hitl.mcp_server import SecureMCPServer


class AskRequest(BaseModel):
    thread_id: str = Field(..., min_length=1)
    question: str = Field(..., min_length=3)


class ApproveRequest(BaseModel):
    approved: bool


def create_app() -> FastAPI:
    app = FastAPI(title="Capstone HITL & Security Help-Desk", version="2027.2")
    mcp = SecureMCPServer()
    graph = build_helpdesk_graph(mcp)

    @app.post("/ask")
    def ask(req: AskRequest) -> dict:
        cfg = {"configurable": {"thread_id": req.thread_id}}
        out = graph.invoke({"question": req.question}, config=cfg)
        if "__interrupt__" in out:
            intr = out["__interrupt__"][0].value
            return {"status": "awaiting_approval", "thread_id": req.thread_id, "pending_action": intr}
        return {
            "status": "blocked" if out.get("blocked") else "completed",
            "thread_id": req.thread_id,
            "approval_status": out.get("approval_status"),
            "ticket_id": out.get("ticket_id"),
            "tool_calls": out.get("tool_calls", []),
            "output_flags": out.get("output_flags", []),
            "answer": out.get("answer", ""),
        }

    @app.post("/approve/{thread_id}")
    def approve(thread_id: str, req: ApproveRequest) -> dict:
        out = resume_approval(graph, thread_id, req.approved)
        return {
            "status": "completed",
            "thread_id": thread_id,
            "approval_status": out.get("approval_status"),
            "ticket_id": out.get("ticket_id"),
            "tool_calls": out.get("tool_calls", []),
            "output_flags": out.get("output_flags", []),
            "answer": out.get("answer", ""),
        }

    return app


app = create_app()
