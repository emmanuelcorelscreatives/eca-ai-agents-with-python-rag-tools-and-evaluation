"""Model tiers and fixed per-request costs for deterministic routing."""

from __future__ import annotations

SMALL_MODEL = "mini-2027"
FRONTIER_MODEL = "frontier-2027"

TIER_MODELS = {
    "small": SMALL_MODEL,
    "frontier": FRONTIER_MODEL,
}

TIER_COST = {
    "small": 0.002,
    "frontier": 0.030,
}
