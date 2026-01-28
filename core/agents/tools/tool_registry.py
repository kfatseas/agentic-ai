"""Tool registry for agent tools."""

from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel

from core.logging import get_logger
from core.security import Permission, RiskLevel, security_policy

logger = get_logger(__name__)


class ToolDefinition(BaseModel):
    """Tool definition."""

    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    function: Optional[Callable] = None
    risk_level: RiskLevel = RiskLevel.READ_ONLY
    required_permissions: List[Permission] = []
    approval_required: bool = False


class ToolRegistry:
    """Registry for agent tools."""

    def __init__(self):
        """Initialize registry."""
        self._tools: Dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition):
        """Register a tool."""
        self._tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name}")

    def get(self, name: str) -> Optional[ToolDefinition]:
        """Get tool by name."""
        return self._tools.get(name)

    def list_tools(self) -> List[ToolDefinition]:
        """List all tools."""
        return list(self._tools.values())

    def execute(self, name: str, **kwargs) -> Any:
        """Execute a tool."""
        tool = self.get(name)
        if not tool:
            raise ValueError(f"Tool not found: {name}")

        if not tool.function:
            raise ValueError(f"Tool {name} has no implementation")

        # Check policy (simplified - would need user permissions in real impl)
        policy = security_policy.get_policy(name)
        if policy and policy.approval_required:
            raise ValueError(f"Tool {name} requires approval")

        return tool.function(**kwargs)


# Global registry
tool_registry = ToolRegistry()
