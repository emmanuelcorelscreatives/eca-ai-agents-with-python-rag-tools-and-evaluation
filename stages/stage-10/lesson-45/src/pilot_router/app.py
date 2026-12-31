"""FastAPI service with cost-aware small-vs-frontier routing and budget alerts."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from pilot_router.budget import BudgetTracker
from pilot_router.classifier import classify_tier
from pilot_router.models import run_model
from pilot_router.pricing import TIER_COST, TIER_MODELS
from pilot_router.schemas import AskRequest, AskResponse

tracker = BudgetTracker(limit=0.050, warn_ratio=0.70)
app = FastAPI(title="Refund Agent Pilot Router")


def reset(limit: float = 0.050) -> None:
    global tracker
    tracker = BudgetTracker(limit=limit, warn_ratio=0.70)


@app.get("/health")
def health() -> dict[str, object]:
    return {"status": "ok", "service": "refund-router", "alerts": len(tracker.alerts)}


@app.get("/alerts")
def get_alerts() -> list[dict[str, object]]:
    return [
        {"tenant": a.tenant, "level": a.level, "spent": a.spent, "limit": a.limit}
        for a in tracker.alerts
    ]


@app.post("/ask")
def ask(body: AskRequest):
    tier = classify_tier(body.question)
    cost = TIER_COST[tier]
    downgraded = False
    if not tracker.fits(body.tenant, cost):
        if tier == "frontier" and tracker.fits(body.tenant, TIER_COST["small"]):
            tier = "small"
            cost = TIER_COST["small"]
            downgraded = True
        else:
            spent = tracker.current_spend(body.tenant)
            return JSONResponse(
                status_code=402,
                content={
                    "answer": "budget limit reached",
                    "model": "none",
                    "tier": "blocked",
                    "cost": 0.0,
                    "spent": spent,
                    "budget_limit": tracker.limit,
                    "alert": "exceeded",
                    "downgraded": False,
                },
            )
    answer = run_model(tier, body.question)
    spent, alert = tracker.record(body.tenant, cost)
    return AskResponse(
        answer=answer,
        model=TIER_MODELS[tier],
        tier=tier,
        cost=cost,
        spent=spent,
        budget_limit=tracker.limit,
        alert=alert,
        downgraded=downgraded,
    )
