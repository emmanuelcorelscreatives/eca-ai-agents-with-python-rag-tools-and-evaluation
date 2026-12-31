"""Per-tenant spend tracker with warning and exceeded budget alerts."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class BudgetAlert:
    tenant: str
    level: str
    spent: float
    limit: float


class BudgetTracker:
    def __init__(self, limit: float = 0.050, warn_ratio: float = 0.70) -> None:
        self.limit = limit
        self.warn_ratio = warn_ratio
        self.spent: dict[str, float] = {}
        self.alerts: list[BudgetAlert] = []

    def current_spend(self, tenant: str) -> float:
        return round(self.spent.get(tenant, 0.0), 4)

    def fits(self, tenant: str, cost: float) -> bool:
        return round(self.current_spend(tenant) + cost, 4) <= self.limit

    def record(self, tenant: str, cost: float) -> tuple[float, str]:
        total = round(self.current_spend(tenant) + cost, 4)
        self.spent[tenant] = total
        ratio = total / self.limit
        if ratio >= 1.0:
            level = "exceeded"
        elif ratio >= self.warn_ratio:
            level = "warning"
        else:
            level = "ok"
        if level != "ok":
            self.alerts.append(BudgetAlert(tenant=tenant, level=level, spent=total, limit=self.limit))
        return total, level
