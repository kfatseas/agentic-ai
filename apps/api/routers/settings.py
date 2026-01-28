"""Settings router."""

from fastapi import APIRouter

from core.config import settings

router = APIRouter()


@router.get("")
async def get_settings():
    """Get current settings (non-sensitive)."""
    return {
        "app_name": settings.app_name,
        "app_version": settings.app_version,
        "chunk_size": settings.chunk_size,
        "chunk_overlap": settings.chunk_overlap,
        "vector_top_k": settings.vector_top_k,
        "ocr_enabled": settings.ocr_enabled,
        "gmail_enabled": settings.gmail_enabled,
        "watch_enabled": settings.watch_enabled,
        "watch_folders": settings.get_watch_folders_list(),
        "allowed_file_types": settings.get_allowed_file_types_list(),
        "require_approval_for_actions": settings.require_approval_for_actions,
        "enable_reflection": settings.enable_reflection,
        "enable_tracing": settings.enable_tracing,
    }
