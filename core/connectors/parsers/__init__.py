"""Parsers module initialization."""

from core.connectors.parsers.docx import DOCXParser
from core.connectors.parsers.html import HTMLParser
from core.connectors.parsers.image import ImageParser
from core.connectors.parsers.pdf import PDFParser
from core.connectors.parsers.xlsx import XLSXParser

__all__ = ["PDFParser", "DOCXParser", "HTMLParser", "XLSXParser", "ImageParser"]
