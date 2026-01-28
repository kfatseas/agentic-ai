"""Excel/XLSX parser."""

from pathlib import Path

import pandas as pd

from core.logging import get_logger

logger = get_logger(__name__)


class XLSXParser:
    """Excel spreadsheet parser."""

    def parse(self, file_path: Path) -> str:
        """
        Parse XLSX file.

        Args:
            file_path: Path to XLSX file

        Returns:
            Extracted text (all sheets combined)
        """
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(file_path)
            sheets_text = []

            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)

                # Convert to text representation
                sheet_text = f"Sheet: {sheet_name}\n"
                sheet_text += df.to_string(index=False)
                sheets_text.append(sheet_text)

            full_text = "\n\n".join(sheets_text)

            logger.info(f"Parsed XLSX: {file_path.name} ({len(excel_file.sheet_names)} sheets)")
            return full_text

        except Exception as e:
            logger.error(f"Failed to parse XLSX {file_path}: {e}")
            raise
