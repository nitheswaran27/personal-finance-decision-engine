from __future__ import annotations

from app.models.plan import PlanRequest, ValidationIssue


class Validator:
    def validate(self, request: PlanRequest) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        if request.age < 18:
            issues.append(
                ValidationIssue(
                    code="underage",
                    severity="BLOCK",
                    message="User must be at least 18 years old.",
                )
            )
        if request.monthly_income <= 0:
            issues.append(
                ValidationIssue(
                    code="income_missing",
                    severity="BLOCK",
                    message="Monthly income must be greater than zero.",
                )
            )
        if request.monthly_expenses < 0:
            issues.append(
                ValidationIssue(
                    code="invalid_expenses",
                    severity="BLOCK",
                    message="Monthly expenses cannot be negative.",
                )
            )
        if request.monthly_income - request.monthly_expenses <= 0:
            issues.append(
                ValidationIssue(
                    code="no_surplus",
                    severity="BLOCK",
                    message="Monthly expenses must be below monthly income to create a plan.",
                )
            )
        if request.emergency_fund_months < 1:
            issues.append(
                ValidationIssue(
                    code="low_emergency_fund",
                    severity="WARN",
                    message="Emergency fund coverage is below 1 month.",
                )
            )
        if request.emergency_fund_months > 12:
            issues.append(
                ValidationIssue(
                    code="high_emergency_fund",
                    severity="WARN",
                    message="Emergency fund coverage exceeds 12 months; consider balance with goals.",
                )
            )
        if request.horizon_years < 1:
            issues.append(
                ValidationIssue(
                    code="short_horizon",
                    severity="WARN",
                    message="Planning horizon is less than 1 year.",
                )
            )
        if request.age >= 60 and request.risk_tolerance == "high":
            issues.append(
                ValidationIssue(
                    code="risk_age_mismatch",
                    severity="WARN",
                    message="High risk tolerance may be mismatched with age 60+.",
                )
            )
        return issues
