from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.core.audit import create_audit_record, get_audit_record, update_audit_response
from app.core.config import get_db_path
from app.models.plan import AuditRecord, PlanRequest, PlanResponse
from app.services.planner import Planner
from app.services.validator import Validator

router = APIRouter()

DISCLAIMERS = [
    "This service provides educational, asset-class level guidance only.",
    "It does not provide financial advice or specific product recommendations.",
    "Consider consulting a qualified professional for personalized guidance.",
]

ASSUMPTIONS = [
    "Inputs are accurate and complete.",
    "Plan ignores taxes, fees, and market impacts.",
    "Allocations are expressed as target percentages across asset classes only.",
]


@router.post("/plan/generate", response_model=PlanResponse)
def generate_plan(request: PlanRequest) -> PlanResponse:
    validator = Validator()
    issues = validator.validate(request)
    blocking = [issue for issue in issues if issue.severity == "BLOCK"]
    warnings = [issue for issue in issues if issue.severity == "WARN"]

    if blocking:
        response = PlanResponse(
            status="refused",
            allocations=[],
            reasons=[issue.message for issue in blocking],
            assumptions=ASSUMPTIONS,
            disclaimers=DISCLAIMERS,
            audit_id=0,
        )
    else:
        planner = Planner()
        allocations = planner.build_allocations(request)
        reasons = [issue.message for issue in warnings]
        if not reasons:
            reasons = ["No blocking safety issues detected."]
        response = PlanResponse(
            status="ok",
            allocations=allocations,
            reasons=reasons,
            assumptions=ASSUMPTIONS,
            disclaimers=DISCLAIMERS,
            audit_id=0,
        )

    db_path = get_db_path()
    audit_id = create_audit_record(db_path, request, response, issues)
    response = response.model_copy(update={"audit_id": audit_id})
    update_audit_response(db_path, audit_id, response)
    return response


@router.get("/audit/{audit_id}", response_model=AuditRecord)
def fetch_audit(audit_id: int) -> AuditRecord:
    record = get_audit_record(get_db_path(), audit_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Audit record not found")
    return record
