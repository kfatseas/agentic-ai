"""FastAPI application main entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from core.config import settings
from core.logging import app_logger
from core.storage import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    app_logger.info("Starting local-agentic-services API server...")
    settings.ensure_directories()
    init_db()
    app_logger.info("API server ready")

    yield

    # Shutdown
    app_logger.info("Shutting down API server...")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A local-first agent platform for small businesses",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else ["http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from apps.api.routers import health, inbox, approvals, docs, agents, traces, settings as settings_router

# Register routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(inbox.router, prefix="/api/inbox", tags=["inbox"])
app.include_router(approvals.router, prefix="/api/approvals", tags=["approvals"])
app.include_router(docs.router, prefix="/api/docs", tags=["documents"])
app.include_router(agents.router, prefix="/api/agents", tags=["agents"])
app.include_router(traces.router, prefix="/api/traces", tags=["traces"])
app.include_router(settings_router.router, prefix="/api/settings", tags=["settings"])

# Serve static files and templates (Web UI)
# app.mount("/static", StaticFiles(directory="apps/api/ui/static"), name="static")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "local-agentic-services API",
        "version": settings.app_version,
        "docs_url": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "apps.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
    )
