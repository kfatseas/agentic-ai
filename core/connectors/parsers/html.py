"""HTML parser."""

from pathlib import Path

from bs4 import BeautifulSoup

from core.logging import get_logger

logger = get_logger(__name__)


class HTMLParser:
    """HTML document parser."""

    def parse(self, file_path: Path) -> str:
        """
        Parse HTML file.

        Args:
            file_path: Path to HTML file

        Returns:
            Extracted text
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()

            soup = BeautifulSoup(html_content, "lxml")

            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()

            # Get text
            text = soup.get_text()

            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = "\n".join(chunk for chunk in chunks if chunk)

            logger.info(f"Parsed HTML: {file_path.name}")
            return text

        except Exception as e:
            logger.error(f"Failed to parse HTML {file_path}: {e}")
            raise
