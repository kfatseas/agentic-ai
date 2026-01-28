"""Text chunking utilities."""

from typing import List, Optional

from pydantic import BaseModel

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)


class TextChunk(BaseModel):
    """Text chunk with metadata."""

    text: str
    char_start: int
    char_end: int
    page_start: Optional[int] = None
    page_end: Optional[int] = None
    chunk_index: int


def chunk_text(
    text: str,
    chunk_size: Optional[int] = None,
    chunk_overlap: Optional[int] = None,
    page_boundaries: Optional[List[int]] = None,
) -> List[TextChunk]:
    """
    Chunk text with overlapping windows.

    Args:
        text: Input text
        chunk_size: Target chunk size in characters
        chunk_overlap: Overlap between chunks
        page_boundaries: Character positions of page breaks

    Returns:
        List of TextChunk objects
    """
    chunk_size = chunk_size or settings.chunk_size
    chunk_overlap = chunk_overlap or settings.chunk_overlap

    if not text or not text.strip():
        return []

    chunks = []
    start = 0
    chunk_index = 0

    while start < len(text):
        # Calculate end position
        end = min(start + chunk_size, len(text))

        # Try to break at sentence boundary
        if end < len(text):
            # Look for sentence endings in the last 20% of the chunk
            search_start = end - int(chunk_size * 0.2)
            sentence_end = text.rfind(". ", search_start, end)
            if sentence_end != -1:
                end = sentence_end + 1

        chunk_text = text[start:end].strip()

        if chunk_text:
            # Determine page range
            page_start = None
            page_end = None
            if page_boundaries:
                page_start = sum(1 for boundary in page_boundaries if boundary <= start) + 1
                page_end = sum(1 for boundary in page_boundaries if boundary <= end) + 1

            chunks.append(
                TextChunk(
                    text=chunk_text,
                    char_start=start,
                    char_end=end,
                    page_start=page_start,
                    page_end=page_end,
                    chunk_index=chunk_index,
                )
            )
            chunk_index += 1

        # Move to next chunk with overlap
        start = end - chunk_overlap
        if start >= len(text) - chunk_overlap:
            break

    logger.info(f"Created {len(chunks)} chunks from text of length {len(text)}")
    return chunks


def chunk_by_paragraphs(text: str, max_chunk_size: int = 1000) -> List[TextChunk]:
    """
    Chunk text by paragraphs, combining until max size.

    Args:
        text: Input text
        max_chunk_size: Maximum chunk size

    Returns:
        List of TextChunk objects
    """
    paragraphs = text.split("\n\n")
    chunks = []
    current_chunk = []
    current_size = 0
    chunk_start = 0
    chunk_index = 0

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        para_size = len(para)

        if current_size + para_size > max_chunk_size and current_chunk:
            # Save current chunk
            chunk_text = "\n\n".join(current_chunk)
            chunks.append(
                TextChunk(
                    text=chunk_text,
                    char_start=chunk_start,
                    char_end=chunk_start + len(chunk_text),
                    chunk_index=chunk_index,
                )
            )
            chunk_index += 1
            chunk_start += len(chunk_text)

            # Start new chunk
            current_chunk = [para]
            current_size = para_size
        else:
            current_chunk.append(para)
            current_size += para_size

    # Add remaining chunk
    if current_chunk:
        chunk_text = "\n\n".join(current_chunk)
        chunks.append(
            TextChunk(
                text=chunk_text,
                char_start=chunk_start,
                char_end=chunk_start + len(chunk_text),
                chunk_index=chunk_index,
            )
        )

    return chunks
