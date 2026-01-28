"""DOCX parser."""

from pathlib import Path

from docx import Document

from core.logging import get_logger

logger = get_logger(__name__)


class DOCXParser:
    """DOCX document parser."""

    def parse(self, file_path: Path) -> str:
        """
        Parse DOCX file.

        Args:
            file_path: Path to DOCX file

        Returns:
            Extracted text
        """
        try:
            doc = Document(str(file_path))
            paragraphs = [para.text for para in doc.paragraphs]
            full_text = "\n\n".join(paragraphs)

            logger.info(f"Parsed DOCX: {file_path.name} ({len(paragraphs)} paragraphs)")
            return full_text

        except Exception as e:
            logger.error(f"Failed to parse DOCX {file_path}: {e}")
            raise
