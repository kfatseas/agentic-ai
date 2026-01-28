"""Security policies and access control."""

from enum import Enum
from typing import List, Optional, Set

from pydantic import BaseModel

from core.logging import get_logger

logger = get_logger(__name__)


class RiskLevel(str, Enum):
    """Risk level classification for tools and actions."""

    READ_ONLY = "read_only"
    LOW_RISK = "low_risk"
    HIGH_RISK = "high_risk"


class Permission(str, Enum):
    """Permission scopes for tools."""

    READ_DOCUMENTS = "read_documents"
    READ_EMAILS = "read_emails"
    WRITE_DOCUMENTS = "write_documents"
    SEND_EMAILS = "send_emails"
    MODIFY_LABELS = "modify_labels"
    CREATE_TASKS = "create_tasks"
    CREATE_APPROVALS = "create_approvals"
    EXECUTE_APPROVALS = "execute_approvals"
    SYSTEM_ADMIN = "system_admin"


class ToolPolicy(BaseModel):
    """Policy configuration for a tool."""

    name: str
    risk_level: RiskLevel
    required_permissions: List[Permission]
    approval_required: bool
    max_execution_time: int = 300  # seconds
    rate_limit_per_minute: Optional[int] = None
    allowed_in_background: bool = True


class SecurityPolicy:
    """Security policy enforcement."""

    def __init__(self):
        self._tool_policies: dict[str, ToolPolicy] = {}
        self._initialize_default_policies()

    def _initialize_default_policies(self):
        """Set up default tool policies."""
        # Read-only tools
        read_tools = [
            ToolPolicy(
                name="search_documents",
                risk_level=RiskLevel.READ_ONLY,
                required_permissions=[Permission.READ_DOCUMENTS],
                approval_required=False,
            ),
            ToolPolicy(
                name="get_document",
                risk_level=RiskLevel.READ_ONLY,
                required_permissions=[Permission.READ_DOCUMENTS],
                approval_required=False,
            ),
            ToolPolicy(
                name="get_email",
                risk_level=RiskLevel.READ_ONLY,
                required_permissions=[Permission.READ_EMAILS],
                approval_required=False,
            ),
            ToolPolicy(
                name="list_recent_emails",
                risk_level=RiskLevel.READ_ONLY,
                required_permissions=[Permission.READ_EMAILS],
                approval_required=False,
            ),
            ToolPolicy(
                name="extract_entities",
                risk_level=RiskLevel.READ_ONLY,
                required_permissions=[],
                approval_required=False,
            ),
        ]

        # Low-risk proposal tools
        proposal_tools = [
            ToolPolicy(
                name="propose_email_reply",
                risk_level=RiskLevel.LOW_RISK,
                required_permissions=[Permission.READ_EMAILS, Permission.CREATE_APPROVALS],
                approval_required=False,  # Proposals don't require approval
            ),
            ToolPolicy(
                name="propose_label_change",
                risk_level=RiskLevel.LOW_RISK,
                required_permissions=[Permission.READ_EMAILS, Permission.CREATE_APPROVALS],
                approval_required=False,
            ),
            ToolPolicy(
                name="propose_create_task",
                risk_level=RiskLevel.LOW_RISK,
                required_permissions=[Permission.CREATE_APPROVALS],
                approval_required=False,
            ),
            ToolPolicy(
                name="propose_file_attachment_as_document",
                risk_level=RiskLevel.LOW_RISK,
                required_permissions=[Permission.READ_EMAILS, Permission.CREATE_APPROVALS],
                approval_required=False,
            ),
        ]

        # High-risk execution tools
        execution_tools = [
            ToolPolicy(
                name="send_email",
                risk_level=RiskLevel.HIGH_RISK,
                required_permissions=[
                    Permission.SEND_EMAILS,
                    Permission.EXECUTE_APPROVALS,
                ],
                approval_required=True,
                allowed_in_background=False,
            ),
            ToolPolicy(
                name="execute_label_change",
                risk_level=RiskLevel.HIGH_RISK,
                required_permissions=[Permission.MODIFY_LABELS, Permission.EXECUTE_APPROVALS],
                approval_required=True,
            ),
            ToolPolicy(
                name="execute_create_task",
                risk_level=RiskLevel.HIGH_RISK,
                required_permissions=[Permission.CREATE_TASKS, Permission.EXECUTE_APPROVALS],
                approval_required=True,
            ),
            ToolPolicy(
                name="execute_file_doc",
                risk_level=RiskLevel.HIGH_RISK,
                required_permissions=[Permission.WRITE_DOCUMENTS, Permission.EXECUTE_APPROVALS],
                approval_required=True,
            ),
        ]

        for tool in read_tools + proposal_tools + execution_tools:
            self._tool_policies[tool.name] = tool

    def get_policy(self, tool_name: str) -> Optional[ToolPolicy]:
        """Get policy for a tool."""
        return self._tool_policies.get(tool_name)

    def is_tool_allowed(
        self,
        tool_name: str,
        user_permissions: Set[Permission],
        has_approval: bool = False,
    ) -> bool:
        """
        Check if tool execution is allowed.

        Args:
            tool_name: Name of the tool
            user_permissions: Set of user permissions
            has_approval: Whether an approval exists

        Returns:
            True if allowed
        """
        policy = self.get_policy(tool_name)
        if not policy:
            logger.warning(f"No policy found for tool: {tool_name}")
            return False

        # Check permissions
        required = set(policy.required_permissions)
        if not required.issubset(user_permissions):
            missing = required - user_permissions
            logger.warning(f"Missing permissions for {tool_name}: {missing}")
            return False

        # Check approval requirement
        if policy.approval_required and not has_approval:
            logger.warning(f"Approval required for {tool_name} but not provided")
            return False

        return True

    def register_tool_policy(self, policy: ToolPolicy):
        """Register or update a tool policy."""
        self._tool_policies[policy.name] = policy
        logger.info(f"Registered policy for tool: {policy.name}")

    def get_all_policies(self) -> List[ToolPolicy]:
        """Get all registered tool policies."""
        return list(self._tool_policies.values())


# Global security policy instance
security_policy = SecurityPolicy()


# File type allowlist
ALLOWED_MIME_TYPES = {
    # Documents
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
    "text/html",
    # Spreadsheets
    "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "text/csv",
    # Images
    "image/png",
    "image/jpeg",
    "image/tiff",
    "image/gif",
}


def is_mime_type_allowed(mime_type: str) -> bool:
    """Check if MIME type is allowed."""
    return mime_type in ALLOWED_MIME_TYPES


def is_file_extension_allowed(filename: str, allowed_extensions: List[str]) -> bool:
    """Check if file extension is allowed."""
    ext = filename.split(".")[-1].lower() if "." in filename else ""
    return ext in allowed_extensions
