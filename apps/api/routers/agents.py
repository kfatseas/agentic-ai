"""Agents router."""

from uuid import UUID

from fastapi import APIRouter
from pydantic import BaseModel

from core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


class AgentRequest(BaseModel):
    """Base agent request model."""

    pass


class EmailConciergeRequest(AgentRequest):
    """Email concierge request."""

    email_id: UUID


class DocOracleRequest(AgentRequest):
    """Document oracle RAG request."""

    query: str
    document_ids: list[UUID] | None = None


class ClauseFinderRequest(AgentRequest):
    """Clause finder request."""

    clause_query: str
    document_ids: list[UUID] | None = None


@router.post("/email_concierge/run")
async def run_email_concierge(request: EmailConciergeRequest):
    """Run email concierge agent."""
    logger.info(f"Running email concierge for email: {request.email_id}")

    # TODO: Implement agent graph execution
    # This would:
    # 1. Load email
    # 2. Route email (classify intent)
    # 3. Retrieve context if needed
    # 4. Draft reply
    # 5. Run reflection (if enabled)
    # 6. Propose actions
    # 7. Create approval requests

    return {
        "status": "pending",
        "message": "Email concierge agent not fully implemented yet",
        "email_id": str(request.email_id),
    }


@router.post("/doc_oracle/run")
async def run_doc_oracle(request: DocOracleRequest):
    """Run document oracle (RAG) agent."""
    logger.info(f"Running doc oracle for query: {request.query}")

    # TODO: Implement RAG pipeline
    # This would:
    # 1. Parse query
    # 2. Retrieve relevant chunks
    # 3. Build context
    # 4. Generate answer with citations
    # 5. Return structured response

    return {
        "status": "pending",
        "message": "Doc oracle agent not fully implemented yet",
        "query": request.query,
    }


@router.post("/clause_finder/run")
async def run_clause_finder(request: ClauseFinderRequest):
    """Run clause finder agent."""
    logger.info(f"Running clause finder for: {request.clause_query}")

    # TODO: Implement clause finder
    # This would:
    # 1. Identify clause type
    # 2. Retrieve high-recall candidates
    # 3. Extract exact clause text
    # 4. Return with page numbers

    return {
        "status": "pending",
        "message": "Clause finder agent not fully implemented yet",
        "clause_query": request.clause_query,
    }
