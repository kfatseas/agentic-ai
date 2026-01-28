"""Approvals router."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.logging import get_logger
from core.storage import ApprovalRequest, ApprovalStatus, get_db_session
from sqlmodel import select

router = APIRouter()
logger = get_logger(__name__)


class ApprovalResponse(BaseModel):
    """Approval response model."""

    id: UUID
    kind: str
    status: str
    rationale: str
    payload: dict
    created_at: str


@router.get("")
async def list_approvals(status: ApprovalStatus = ApprovalStatus.PENDING) -> List[ApprovalResponse]:
    """List approval requests."""
    with get_db_session() as session:
        statement = (
            select(ApprovalRequest)
            .where(ApprovalRequest.status == status)
            .order_by(ApprovalRequest.created_at.desc())
        )

        approvals = session.exec(statement).all()

        return [
            ApprovalResponse(
                id=approval.id,
                kind=approval.kind.value,
                status=approval.status.value,
                rationale=approval.rationale,
                payload=approval.payload_json,
                created_at=approval.created_at.isoformat(),
            )
            for approval in approvals
        ]


@router.post("/{approval_id}/approve")
async def approve_request(approval_id: UUID):
    """Approve a request."""
    with get_db_session() as session:
        approval = session.get(ApprovalRequest, approval_id)

        if not approval:
            raise HTTPException(status_code=404, detail="Approval not found")

        if approval.status != ApprovalStatus.PENDING:
            raise HTTPException(status_code=400, detail="Approval already decided")

        approval.status = ApprovalStatus.APPROVED
        session.add(approval)
        session.commit()

        logger.info(f"Approved request: {approval_id}")

        # TODO: Execute the approved action
        # This would trigger the actual tool execution

        return {"status": "approved", "approval_id": str(approval_id)}


@router.post("/{approval_id}/reject")
async def reject_request(approval_id: UUID):
    """Reject a request."""
    with get_db_session() as session:
        approval = session.get(ApprovalRequest, approval_id)

        if not approval:
            raise HTTPException(status_code=404, detail="Approval not found")

        if approval.status != ApprovalStatus.PENDING:
            raise HTTPException(status_code=400, detail="Approval already decided")

        approval.status = ApprovalStatus.REJECTED
        session.add(approval)
        session.commit()

        logger.info(f"Rejected request: {approval_id}")

        return {"status": "rejected", "approval_id": str(approval_id)}
