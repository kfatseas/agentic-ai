"""Inbox (email) router."""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.logging import get_logger
from core.storage import EmailMessage, EmailProcessedStatus, get_db_session
from sqlmodel import select

router = APIRouter()
logger = get_logger(__name__)


class EmailResponse(BaseModel):
    """Email response model."""

    id: UUID
    from_addr: str
    subject: str
    body_text: str
    received_at: str
    processed_status: str
    labels: list


@router.get("")
async def list_emails(
    status: Optional[EmailProcessedStatus] = None,
    limit: int = 50,
) -> List[EmailResponse]:
    """List emails."""
    with get_db_session() as session:
        statement = select(EmailMessage)

        if status:
            statement = statement.where(EmailMessage.processed_status == status)

        statement = statement.order_by(EmailMessage.received_at.desc()).limit(limit)

        emails = session.exec(statement).all()

        return [
            EmailResponse(
                id=email.id,
                from_addr=email.from_addr,
                subject=email.subject,
                body_text=email.body_text[:200] + "..." if len(email.body_text) > 200 else email.body_text,
                received_at=email.received_at.isoformat(),
                processed_status=email.processed_status.value,
                labels=email.labels_json.get("labels", []),
            )
            for email in emails
        ]


@router.get("/{email_id}")
async def get_email(email_id: UUID):
    """Get email by ID."""
    with get_db_session() as session:
        email = session.get(EmailMessage, email_id)

        if not email:
            raise HTTPException(status_code=404, detail="Email not found")

        return {
            "id": email.id,
            "gmail_message_id": email.gmail_message_id,
            "thread_id": email.thread_id,
            "from_addr": email.from_addr,
            "to_addrs": email.to_addrs,
            "cc_addrs": email.cc_addrs,
            "subject": email.subject,
            "body_text": email.body_text,
            "body_html": email.body_html,
            "received_at": email.received_at.isoformat(),
            "labels": email.labels_json,
            "processed_status": email.processed_status.value,
            "attachments": email.attachments_json,
        }
