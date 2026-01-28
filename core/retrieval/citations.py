"""Citation extraction and mapping."""

from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel

from core.config import settings
from core.logging import get_logger
from core.storage import Chunk, Document, get_db_session

logger = get_logger(__name__)


class Citation(BaseModel):
    """Citation with source information."""

    document_id: UUID
    document_title: str
    chunk_id: UUID
    chunk_text: str
    page_start: Optional[int] = None
    page_end: Optional[int] = None
    similarity_score: float
    char_start: int
    char_end: int


class CitationBuilder:
    """Build citations from search results."""

    def __init__(self, citation_window: Optional[int] = None):
        """
        Initialize citation builder.

        Args:
            citation_window: Characters of context around citation
        """
        self.citation_window = citation_window or settings.citation_window

    def build_citations(
        self, chunk_ids: List[UUID], similarity_scores: List[float]
    ) -> List[Citation]:
        """
        Build citations from chunk IDs.

        Args:
            chunk_ids: List of chunk UUIDs
            similarity_scores: Corresponding similarity scores

        Returns:
            List of Citation objects
        """
        if not chunk_ids:
            return []

        citations = []

        with get_db_session() as session:
            for chunk_id, score in zip(chunk_ids, similarity_scores):
                # Get chunk
                chunk = session.get(Chunk, chunk_id)
                if not chunk:
                    logger.warning(f"Chunk {chunk_id} not found")
                    continue

                # Get document
                document = session.get(Document, chunk.document_id)
                if not document:
                    logger.warning(f"Document {chunk.document_id} not found")
                    continue

                citations.append(
                    Citation(
                        document_id=document.id,
                        document_title=document.title,
                        chunk_id=chunk.id,
                        chunk_text=chunk.text,
                        page_start=chunk.page_start,
                        page_end=chunk.page_end,
                        similarity_score=score,
                        char_start=chunk.char_start,
                        char_end=chunk.char_end,
                    )
                )

        return citations

    def format_citation(self, citation: Citation) -> str:
        """
        Format citation for display.

        Args:
            citation: Citation object

        Returns:
            Formatted citation string
        """
        page_info = ""
        if citation.page_start:
            if citation.page_start == citation.page_end:
                page_info = f", Page {citation.page_start}"
            else:
                page_info = f", Pages {citation.page_start}-{citation.page_end}"

        return f"[Source: {citation.document_title}{page_info}]"

    def get_citation_context(
        self, citation: Citation, document_text: str
    ) -> str:
        """
        Get context around citation.

        Args:
            citation: Citation object
            document_text: Full document text

        Returns:
            Text with context window
        """
        start = max(0, citation.char_start - self.citation_window)
        end = min(len(document_text), citation.char_end + self.citation_window)

        context = document_text[start:end]

        # Add ellipsis if truncated
        if start > 0:
            context = "..." + context
        if end < len(document_text):
            context = context + "..."

        return context

    def deduplicate_citations(
        self, citations: List[Citation], similarity_threshold: float = 0.95
    ) -> List[Citation]:
        """
        Remove duplicate or highly overlapping citations.

        Args:
            citations: List of citations
            similarity_threshold: Threshold for considering citations duplicates

        Returns:
            Deduplicated citations
        """
        if not citations:
            return []

        # Group by document
        by_document = {}
        for citation in citations:
            doc_id = citation.document_id
            if doc_id not in by_document:
                by_document[doc_id] = []
            by_document[doc_id].append(citation)

        # Keep best citation per document
        deduplicated = []
        for doc_citations in by_document.values():
            # Sort by similarity score
            doc_citations.sort(key=lambda c: c.similarity_score, reverse=True)
            deduplicated.append(doc_citations[0])

        # Sort final list by similarity
        deduplicated.sort(key=lambda c: c.similarity_score, reverse=True)
        return deduplicated
