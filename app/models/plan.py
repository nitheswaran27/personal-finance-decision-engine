from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Severity = Literal["BLOCK", "WARN"]
RiskTolerance = Literal["low", "medium", "high"]
PlanStatus = Literal["ok", "refused"]
AssetClass = Literal["cash", "debt", "equity"]


class ValidationIssue(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    code: str
    severity: Severity
    message: str


class PlanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    age: int = Field(ge=0)
    monthly_income: float = Field(ge=0)
    monthly_expenses: float = Field(ge=0)
    emergency_fund_months: int = Field(ge=0)
    risk_tolerance: RiskTolerance
    horizon_years: int = Field(ge=0)


class Allocation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    asset_class: AssetClass
    percentage: int = Field(ge=0, le=100)


class PlanResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    status: PlanStatus
    allocations: list[Allocation]
    reasons: list[str]
    assumptions: list[str]
    disclaimers: list[str]
    audit_id: int


class AuditRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    id: int
    created_at: datetime
    request: PlanRequest
    response: PlanResponse
    issues: list[ValidationIssue]
