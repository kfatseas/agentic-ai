"""Agent state schemas."""

from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel


class RouteType(str, Enum):
    """Email routing types."""

    SALES = "sales"
    SUPPORT = "support"
    INVOICE = "invoice"
    APPOINTMENT = "appointment"
    INFO_REQUEST = "info_request"
    SPAM = "spam"
    OTHER = "other"


class AgentState(BaseModel):
    """Base agent state."""

    conversation_id: Optional[str] = None
    input: Dict[str, Any] = {}
    context: Dict[str, Any] = {}
    errors: List[str] = []
    final_output: Dict[str, Any] = {}


class EmailConciergeState(AgentState):
    """Email concierge agent state."""

    email_id: Optional[UUID] = None
    route: Optional[RouteType] = None
    draft_reply: Optional[str] = None
    suggested_labels: List[str] = []
    suggested_tasks: List[Dict[str, Any]] = []
    approval_ids: List[UUID] = []
    retrieved_docs: List[UUID] = []


class DocOracleState(AgentState):
    """Document oracle (RAG) agent state."""

    query: str = ""
    retrieved_chunks: List[Dict[str, Any]] = []
    answer: str = ""
    citations: List[Dict[str, Any]] = []


class ClauseFinderState(AgentState):
    """Clause finder agent state."""

    clause_query: str = ""
    document_filter: Optional[List[UUID]] = None
    candidates: List[Dict[str, Any]] = []
    selected_clauses: List[Dict[str, Any]] = []
