from __future__ import annotations

from app.models.plan import Allocation, PlanRequest


class Planner:
    def build_allocations(self, request: PlanRequest) -> list[Allocation]:
        if request.risk_tolerance == "low":
            cash, debt, equity = 50, 40, 10
        elif request.risk_tolerance == "medium":
            cash, debt, equity = 30, 40, 30
        else:
            cash, debt, equity = 20, 30, 50

        if request.emergency_fund_months < 1:
            cash, equity = self._shift(equity, cash, 20)
        elif request.emergency_fund_months < 3:
            cash, equity = self._shift(equity, cash, 10)

        if request.horizon_years < 5:
            debt, equity = self._shift(equity, debt, 10)

        allocations = [
            Allocation(asset_class="cash", percentage=cash),
            Allocation(asset_class="debt", percentage=debt),
            Allocation(asset_class="equity", percentage=equity),
        ]
        self._normalize(allocations)
        return allocations

    @staticmethod
    def _shift(source: int, target: int, amount: int) -> tuple[int, int]:
        transfer = min(source, amount)
        return target + transfer, source - transfer

    @staticmethod
    def _normalize(allocations: list[Allocation]) -> None:
        total = sum(item.percentage for item in allocations)
        if total == 100:
            return
        diff = 100 - total
        allocations[0].percentage += diff
