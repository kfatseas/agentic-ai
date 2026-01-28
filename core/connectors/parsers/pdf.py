"""PDF parser."""

from pathlib import Path
from typing import List, Optional, Tuple

import pypdf

from core.logging import get_logger

logger = get_logger(__name__)


class PDFParser:
    """PDF document parser."""

    def parse(self, file_path: Path) -> Tuple[str, List[int]]:
        """
        Parse PDF file.

        Args:
            file_path: Path to PDF file

        Returns:
            Tuple of (full_text, page_boundaries)
            page_boundaries: Character positions where pages start
        """
        try:
            reader = pypdf.PdfReader(str(file_path))
            full_text = ""
            page_boundaries = [0]

            for page in reader.pages:
                page_text = page.extract_text()
                full_text += page_text + "\n"
                page_boundaries.append(len(full_text))

            logger.info(f"Parsed PDF: {file_path.name} ({len(reader.pages)} pages)")
            return full_text, page_boundaries[:-1]  # Remove last boundary

        except Exception as e:
            logger.error(f"Failed to parse PDF {file_path}: {e}")
            raise

    def has_text_layer(self, file_path: Path) -> bool:
        """Check if PDF has extractable text."""
        try:
            reader = pypdf.PdfReader(str(file_path))
            if len(reader.pages) == 0:
                return False

            # Check first page
            first_page_text = reader.pages[0].extract_text().strip()
            return len(first_page_text) > 50  # Threshold for "has text"

        except Exception as e:
            logger.error(f"Error checking PDF text layer: {e}")
            return False
