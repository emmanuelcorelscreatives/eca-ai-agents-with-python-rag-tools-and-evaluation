# Lesson 47 Challenge: Add Reviewer Identity & Approval Audit Log

Extend `capstone_hitl` so that:
1. `ApproveRequest` accepts a required `reviewer: str` field.
2. `human_approval` records `(thread_id, reviewer, approved, ticket_id)` in an audit log list on the FastAPI app.
3. Add a `GET /audit` endpoint and a `pytest` test confirming both approved and rejected decisions appear in `/audit`.
