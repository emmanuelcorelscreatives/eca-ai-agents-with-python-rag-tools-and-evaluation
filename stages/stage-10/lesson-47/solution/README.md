# Lesson 47 Challenge Solution Outline

1. Add `reviewer: str = Field(..., min_length=2)` to `ApproveRequest` in `src/capstone_hitl/app.py`.
2. Pass `reviewer` inside `Command(resume={"approved": req.approved, "reviewer": req.reviewer})` and append an audit entry inside `app.py`.
3. Expose `GET /audit` returning `{"entries": audit_log}` and assert both approval and rejection entries in `tests/test_capstone_hitl.py`.
