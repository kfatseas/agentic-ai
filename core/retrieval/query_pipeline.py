"""Query pipeline for retrieval."""

from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel

from core.embeddings import get_embedder
from core.logging import get_logger
from core.retrieval.citations import Citation, CitationBuilder
from core.retrieval.vector_store_sqlite import VectorStore
from core.storage import Chunk, Document, get_db_session

logger = get_logger(__name__)


class SearchResult(BaseModel):
    """Search result with citations."""

    query: str
    citations: List[Citation]
    context_text: str


class QueryPipeline:
    """RAG query pipeline."""

    def __init__(self):
        """Initialize query pipeline."""
        self.embedder = get_embedder()
        self.vector_store = VectorStore()
        self.citation_builder = CitationBuilder()

    def search(
        self,
        query: str,
        top_k: int = 10,
        document_ids: Optional[List[UUID]] = None,
    ) -> SearchResult:
        """
        Execute search query.

        Args:
            query: Search query
            top_k: Number of results
            document_ids: Optional filter by document IDs

        Returns:
            SearchResult with citations
        """
        logger.info(f"Searching for: {query}")

        # Embed query
        query_embedding = self.embedder.embed(query)

        # Get relevant chunk IDs if filtering by documents
        chunk_filter = None
        if document_ids:
            chunk_filter = self._get_chunks_for_documents(document_ids)

        # Search vector store
        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            chunk_ids=chunk_filter,
        )

        if not results:
            logger.info("No results found")
            return SearchResult(query=query, citations=[], context_text="")

        # Build citations
        chunk_ids = [chunk_id for chunk_id, _ in results]
        scores = [score for _, score in results]
        citations = self.citation_builder.build_citations(chunk_ids, scores)

        # Deduplicate
        citations = self.citation_builder.deduplicate_citations(citations)

        # Build context text
        context_text = self._build_context(citations)

        logger.info(f"Found {len(citations)} relevant citations")
        return SearchResult(
            query=query,
            citations=citations,
            context_text=context_text,
        )

    def _get_chunks_for_documents(self, document_ids: List[UUID]) -> List[UUID]:
        """Get all chunk IDs for given documents."""
        with get_db_session() as session:
            chunks = session.query(Chunk).filter(
                Chunk.document_id.in_([str(did) for did in document_ids])
            ).all()
            return [chunk.id for chunk in chunks]

    def _build_context(self, citations: List[Citation]) -> str:
        """Build context string from citations."""
        context_parts = []

        for i, citation in enumerate(citations, 1):
            formatted_citation = self.citation_builder.format_citation(citation)
            context_parts.append(
                f"[{i}] {formatted_citation}\n{citation.chunk_text}\n"
            )

        return "\n".join(context_parts)

    def get_document_chunks(self, document_id: UUID) -> List[Chunk]:
        """Get all chunks for a document."""
        with get_db_session() as session:
            chunks = (
                session.query(Chunk)
                .filter(Chunk.document_id == document_id)
                .order_by(Chunk.chunk_index)
                .all()
            )
            return chunks
