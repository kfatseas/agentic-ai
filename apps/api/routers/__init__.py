"""API routers module initialization."""

from apps.api.routers import agents, approvals, docs, health, inbox, settings, traces

__all__ = ["health", "inbox", "approvals", "docs", "agents", "traces", "settings"]
