"""Document search and retrieval tools."""

from typing import List, Optional
from uuid import UUID

from core.logging import get_logger
from core.retrieval import QueryPipeline

logger = get_logger(__name__)


def search_documents(
    query: str,
    top_k: int = 10,
    document_ids: Optional[List[UUID]] = None,
) -> dict:
    """
    Search documents tool.

    Args:
        query: Search query
        top_k: Number of results
        document_ids: Optional document filter

    Returns:
        Search results with citations
    """
    pipeline = QueryPipeline()
    result = pipeline.search(query=query, top_k=top_k, document_ids=document_ids)

    return {
        "query": result.query,
        "context": result.context_text,
        "citations": [
            {
                "document_id": str(c.document_id),
                "document_title": c.document_title,
                "chunk_text": c.chunk_text[:200],
                "page_start": c.page_start,
                "page_end": c.page_end,
                "score": c.similarity_score,
            }
            for c in result.citations
        ],
    }


def get_document(document_id: UUID) -> dict:
    """
    Get document by ID tool.

    Args:
        document_id: Document UUID

    Returns:
        Document with chunks
    """
    from core.storage import Document, get_db_session

    with get_db_session() as session:
        doc = session.get(Document, document_id)

        if not doc:
            return {"error": "Document not found"}

        pipeline = QueryPipeline()
        chunks = pipeline.get_document_chunks(document_id)

        return {
            "id": str(doc.id),
            "title": doc.title,
            "source_type": doc.source_type.value,
            "created_at": doc.created_at.isoformat(),
            "chunks": [
                {
                    "text": chunk.text,
                    "page_start": chunk.page_start,
                    "page_end": chunk.page_end,
                }
                for chunk in chunks
            ],
        }
