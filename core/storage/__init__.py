"""Storage module initialization."""

from core.storage.db import engine, get_db_session, get_session, init_db
from core.storage.models import (
    AgentEvent,
    AgentEventType,
    AgentRun,
    AgentRunStatus,
    ApprovalKind,
    ApprovalRequest,
    ApprovalStatus,
    Chunk,
    DocPage,
    Document,
    EmailAttachment,
    EmailMessage,
    EmailProcessedStatus,
    OCRStatus,
    ParseStatus,
    SourceType,
    Task,
    TaskSource,
    TaskStatus,
)

__all__ = [
    # Database
    "engine",
    "init_db",
    "get_session",
    "get_db_session",
    # Models
    "Document",
    "DocPage",
    "Chunk",
    "EmailMessage",
    "EmailAttachment",
    "ApprovalRequest",
    "Task",
    "AgentRun",
    "AgentEvent",
    # Enums
    "SourceType",
    "ParseStatus",
    "OCRStatus",
    "EmailProcessedStatus",
    "ApprovalStatus",
    "ApprovalKind",
    "TaskStatus",
    "TaskSource",
    "AgentRunStatus",
    "AgentEventType",
]
