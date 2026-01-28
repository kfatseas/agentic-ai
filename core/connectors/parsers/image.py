"""Image parser using OCR."""

from pathlib import Path

from PIL import Image
import pytesseract

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)


class ImageParser:
    """Image document parser with OCR."""

    def __init__(self):
        """Initialize image parser."""
        if settings.tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_path

    def parse(self, file_path: Path) -> str:
        """
        Parse image file using OCR.

        Args:
            file_path: Path to image file

        Returns:
            Extracted text
        """
        if not settings.ocr_enabled:
            logger.warning("OCR is disabled in settings")
            return ""

        try:
            image = Image.open(file_path)

            # Perform OCR
            text = pytesseract.image_to_string(
                image,
                lang=settings.ocr_languages,
                config=f"--dpi {settings.ocr_dpi}",
            )

            logger.info(f"Parsed image with OCR: {file_path.name}")
            return text.strip()

        except Exception as e:
            logger.error(f"Failed to parse image {file_path}: {e}")
            raise
