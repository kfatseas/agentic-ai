"""Database initialization script."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.config import settings
from core.logging import app_logger
from core.storage import init_db


def main():
    """Initialize database."""
    app_logger.info("Initializing database...")

    # Ensure directories exist
    settings.ensure_directories()

    # Create tables
    init_db()

    app_logger.info(f"Database initialized at: {settings.database_url}")
    app_logger.info("Done!")


if __name__ == "__main__":
    main()
