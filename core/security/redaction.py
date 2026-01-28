"""Security utilities for redacting sensitive information."""

import re
from typing import Any, Dict, List, Pattern

from core.logging import get_logger

logger = get_logger(__name__)


# Redaction patterns
PATTERNS: Dict[str, Pattern] = {
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"),
    "phone": re.compile(r"\b(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"),
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "credit_card": re.compile(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"),
    "api_key": re.compile(r"\b[A-Za-z0-9_-]{32,}\b"),
    "password": re.compile(r'(?i)(password|passwd|pwd)[\s:=]+[^\s]+'),
}


def redact_text(
    text: str,
    patterns: List[str] = None,
    replacement: str = "[REDACTED]",
) -> str:
    """
    Redact sensitive information from text.

    Args:
        text: Input text
        patterns: List of pattern names to apply (default: all)
        replacement: Replacement string

    Returns:
        Redacted text
    """
    if not text:
        return text

    patterns_to_use = patterns or list(PATTERNS.keys())
    redacted = text

    for pattern_name in patterns_to_use:
        if pattern_name in PATTERNS:
            redacted = PATTERNS[pattern_name].sub(replacement, redacted)

    return redacted


def redact_dict(
    data: Dict[str, Any],
    sensitive_keys: List[str] = None,
    replacement: str = "[REDACTED]",
) -> Dict[str, Any]:
    """
    Redact sensitive keys in a dictionary.

    Args:
        data: Input dictionary
        sensitive_keys: List of keys to redact
        replacement: Replacement value

    Returns:
        Dictionary with redacted values
    """
    if not data:
        return data

    default_sensitive_keys = [
        "password",
        "passwd",
        "pwd",
        "secret",
        "token",
        "api_key",
        "apikey",
        "access_token",
        "refresh_token",
        "private_key",
        "credential",
    ]
    keys_to_redact = set((sensitive_keys or []) + default_sensitive_keys)

    redacted = {}
    for key, value in data.items():
        if any(sensitive_key in key.lower() for sensitive_key in keys_to_redact):
            redacted[key] = replacement
        elif isinstance(value, dict):
            redacted[key] = redact_dict(value, sensitive_keys, replacement)
        elif isinstance(value, str):
            redacted[key] = redact_text(value, replacement=replacement)
        else:
            redacted[key] = value

    return redacted


def mask_email(email: str) -> str:
    """
    Mask email address for display.

    Example: john.doe@example.com -> j***e@example.com

    Args:
        email: Email address

    Returns:
        Masked email
    """
    if not email or "@" not in email:
        return email

    local, domain = email.split("@", 1)
    if len(local) <= 2:
        masked_local = "*" * len(local)
    else:
        masked_local = local[0] + "*" * (len(local) - 2) + local[-1]

    return f"{masked_local}@{domain}"


def mask_text(text: str, visible_chars: int = 4) -> str:
    """
    Mask text showing only first and last characters.

    Args:
        text: Input text
        visible_chars: Number of visible characters at start/end

    Returns:
        Masked text
    """
    if not text or len(text) <= visible_chars * 2:
        return "*" * len(text)

    return text[:visible_chars] + "*" * (len(text) - visible_chars * 2) + text[-visible_chars:]


def is_pii_detected(text: str) -> bool:
    """
    Check if text contains potential PII.

    Args:
        text: Input text

    Returns:
        True if PII patterns detected
    """
    if not text:
        return False

    for pattern in PATTERNS.values():
        if pattern.search(text):
            return True

    return False


def get_safe_excerpt(text: str, max_length: int = 200) -> str:
    """
    Get safe excerpt of text with redaction.

    Args:
        text: Input text
        max_length: Maximum length of excerpt

    Returns:
        Safe, redacted excerpt
    """
    if not text:
        return ""

    # Redact sensitive info
    safe_text = redact_text(text)

    # Truncate if needed
    if len(safe_text) > max_length:
        safe_text = safe_text[:max_length] + "..."

    return safe_text
