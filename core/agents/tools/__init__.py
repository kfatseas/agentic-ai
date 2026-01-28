"""Agent tools module initialization."""

from core.agents.tools.doc_tools import get_document, search_documents
from core.agents.tools.tool_registry import ToolDefinition, ToolRegistry, tool_registry

__all__ = [
    "ToolDefinition",
    "ToolRegistry",
    "tool_registry",
    "search_documents",
    "get_document",
]
