"""Database models for local-agentic-services."""

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Column, Field, JSON, SQLModel


# Enums
class SourceType(str, Enum):
    """Document source type."""

    FILESYSTEM = "filesystem"
    EMAIL_ATTACHMENT = "email_attachment"
    MANUAL_UPLOAD = "manual_upload"


class ParseStatus(str, Enum):
    """Document parse status."""

    PENDING = "pending"
    PARSED = "parsed"
    FAILED = "failed"


class OCRStatus(str, Enum):
    """OCR processing status."""

    SKIPPED = "skipped"
    DONE = "done"
    FAILED = "failed"


class EmailProcessedStatus(str, Enum):
    """Email processing status."""

    NEW = "new"
    TRIAGED = "triaged"
    DRAFTED = "drafted"
    ACTIONED = "actioned"
    IGNORED = "ignored"


class ApprovalStatus(str, Enum):
    """Approval request status."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


class ApprovalKind(str, Enum):
    """Types of approval requests."""

    SEND_EMAIL = "send_email"
    APPLY_LABEL = "apply_label"
    CREATE_TASK = "create_task"
    FILE_DOC = "file_doc"
    OTHER = "other"


class TaskStatus(str, Enum):
    """Task status."""

    OPEN = "open"
    DONE = "done"


class TaskSource(str, Enum):
    """Task creation source."""

    EMAIL = "email"
    USER = "user"
    AGENT = "agent"


class AgentRunStatus(str, Enum):
    """Agent run status."""

    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class AgentEventType(str, Enum):
    """Agent event types for tracing."""

    LLM_CALL = "llm_call"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    ROUTING = "routing"
    ERROR = "error"
    APPROVAL_WAIT = "approval_wait"


# Document Models
class Document(SQLModel, table=True):
    """Document entity."""

    __tablename__ = "documents"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    source_type: SourceType
    source_uri: str = Field(index=True)
    title: str
    mime_type: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    hash: str = Field(index=True)
    parse_status: ParseStatus = Field(default=ParseStatus.PENDING)
    ocr_status: OCRStatus = Field(default=OCRStatus.SKIPPED)
    metadata_json: dict = Field(default={}, sa_column=Column(JSON))


class DocPage(SQLModel, table=True):
    """Document page (for PDFs and images)."""

    __tablename__ = "doc_pages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    document_id: UUID = Field(foreign_key="documents.id", index=True)
    page_number: int
    text: str
    bbox_map_json: dict = Field(default={}, sa_column=Column(JSON))


class Chunk(SQLModel, table=True):
    """Text chunk with embedding."""

    __tablename__ = "chunks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    document_id: UUID = Field(foreign_key="documents.id", index=True)
    chunk_index: int
    text: str
    char_start: int
    char_end: int
    page_start: Optional[int] = None
    page_end: Optional[int] = None
    # Note: embedding stored separately in vector table
    keywords_json: dict = Field(default={}, sa_column=Column(JSON))


# Email Models
class EmailMessage(SQLModel, table=True):
    """Email message entity."""

    __tablename__ = "email_messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    gmail_message_id: Optional[str] = Field(default=None, index=True)
    thread_id: Optional[str] = Field(default=None, index=True)
    from_addr: str
    to_addrs: str  # JSON array as string
    cc_addrs: Optional[str] = None  # JSON array as string
    subject: str
    body_text: str
    body_html: Optional[str] = None
    received_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    labels_json: dict = Field(default={}, sa_column=Column(JSON))
    processed_status: EmailProcessedStatus = Field(default=EmailProcessedStatus.NEW, index=True)
    attachments_json: dict = Field(default={}, sa_column=Column(JSON))


class EmailAttachment(SQLModel, table=True):
    """Email attachment entity."""

    __tablename__ = "email_attachments"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email_message_id: UUID = Field(foreign_key="email_messages.id", index=True)
    filename: str
    mime_type: str
    blob_path: str
    linked_document_id: Optional[UUID] = Field(default=None, foreign_key="documents.id")


# Approval Models
class ApprovalRequest(SQLModel, table=True):
    """HITL approval request."""

    __tablename__ = "approval_requests"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    kind: ApprovalKind
    status: ApprovalStatus = Field(default=ApprovalStatus.PENDING, index=True)
    requested_by: str  # "agent" or "user"
    payload_json: dict = Field(default={}, sa_column=Column(JSON))
    rationale: str
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    decided_at: Optional[datetime] = None
    decided_by: Optional[str] = None


# Task Models
class Task(SQLModel, table=True):
    """Task entity (CRM-lite)."""

    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str
    description: str
    status: TaskStatus = Field(default=TaskStatus.OPEN, index=True)
    source: TaskSource
    related_email_id: Optional[UUID] = Field(default=None, foreign_key="email_messages.id")
    related_document_id: Optional[UUID] = Field(default=None, foreign_key="documents.id")
    due_date: Optional[datetime] = None
    tags_json: dict = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# Trace Models
class AgentRun(SQLModel, table=True):
    """Agent execution run."""

    __tablename__ = "agent_runs"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    graph_name: str = Field(index=True)
    input_json: dict = Field(default={}, sa_column=Column(JSON))
    output_json: dict = Field(default={}, sa_column=Column(JSON))
    status: AgentRunStatus = Field(default=AgentRunStatus.RUNNING, index=True)
    started_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    ended_at: Optional[datetime] = None
    error_message: Optional[str] = None


class AgentEvent(SQLModel, table=True):
    """Agent execution event (observability)."""

    __tablename__ = "agent_events"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    run_id: UUID = Field(foreign_key="agent_runs.id", index=True)
    ts: datetime = Field(default_factory=datetime.utcnow, index=True)
    type: AgentEventType
    content_json: dict = Field(default={}, sa_column=Column(JSON))
