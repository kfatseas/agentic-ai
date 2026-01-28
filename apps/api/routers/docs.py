"""Documents router."""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.logging import get_logger
from core.retrieval import QueryPipeline, SearchResult
from core.storage import Document, get_db_session
from sqlmodel import select

router = APIRouter()
logger = get_logger(__name__)


class SearchRequest(BaseModel):
    """Search request model."""

    query: str
    top_k: int = 10
    document_ids: Optional[List[UUID]] = None


@router.post("/search")
async def search_documents(request: SearchRequest) -> SearchResult:
    """Search documents."""
    pipeline = QueryPipeline()

    result = pipeline.search(
        query=request.query,
        top_k=request.top_k,
        document_ids=request.document_ids,
    )

    return result


@router.get("")
async def list_documents(limit: int = 100):
    """List documents."""
    with get_db_session() as session:
        statement = select(Document).order_by(Document.created_at.desc()).limit(limit)
        documents = session.exec(statement).all()

        return [
            {
                "id": doc.id,
                "title": doc.title,
                "source_type": doc.source_type.value,
                "mime_type": doc.mime_type,
                "created_at": doc.created_at.isoformat(),
                "parse_status": doc.parse_status.value,
            }
            for doc in documents
        ]


@router.get("/{document_id}")
async def get_document(document_id: UUID):
    """Get document by ID."""
    with get_db_session() as session:
        document = session.get(Document, document_id)

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        # Get chunks
        pipeline = QueryPipeline()
        chunks = pipeline.get_document_chunks(document_id)

        return {
            "id": document.id,
            "title": document.title,
            "source_type": document.source_type.value,
            "source_uri": document.source_uri,
            "mime_type": document.mime_type,
            "created_at": document.created_at.isoformat(),
            "updated_at": document.updated_at.isoformat(),
            "parse_status": document.parse_status.value,
            "ocr_status": document.ocr_status.value,
            "metadata": document.metadata_json,
            "chunks": [
                {
                    "id": chunk.id,
                    "chunk_index": chunk.chunk_index,
                    "text": chunk.text,
                    "page_start": chunk.page_start,
                    "page_end": chunk.page_end,
                }
                for chunk in chunks
            ],
        }
