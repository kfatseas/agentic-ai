"""Configuration management for local-agentic-services."""

from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "local-agentic-services"
    app_version: str = "0.1.0"
    debug: bool = False
    log_level: str = "INFO"

    # API Server
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 1

    # Database
    database_url: str = "sqlite:///./data/app.db"
    database_echo: bool = False

    # Data Directories
    data_dir: Path = Path("./data")
    blobs_dir: Path = Path("./data/blobs")
    indexes_dir: Path = Path("./data/indexes")
    logs_dir: Path = Path("./data/logs")

    # LLM Settings
    llm_model_path: Path = Path("./models/mistral-7b-instruct-v0.2.Q4_K_M.gguf")
    llm_context_length: int = 4096
    llm_temperature: float = 0.7
    llm_max_tokens: int = 2048
    llm_n_gpu_layers: int = 0
    llm_n_threads: int = 4

    # Embeddings
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_device: str = "cpu"
    embedding_batch_size: int = 32

    # Retrieval
    chunk_size: int = 600
    chunk_overlap: int = 100
    vector_top_k: int = 10
    citation_window: int = 200

    # OCR
    tesseract_path: str = "tesseract"
    tessdata_prefix: str = ""
    ocr_languages: str = "eng"
    ocr_dpi: int = 300
    ocr_enabled: bool = True

    # Gmail
    gmail_credentials_path: Path = Path("./config/gmail_credentials.json")
    gmail_token_path: Path = Path("./config/gmail_token.json")
    gmail_poll_interval: int = 300
    gmail_max_results: int = 50
    gmail_enabled: bool = False

    # Filesystem Watcher
    watch_folders: str = "./data/watch_folder"
    watch_poll_interval: int = 30
    watch_enabled: bool = True

    # Security
    auth_enabled: bool = False
    auth_secret_key: str = "change-me-in-production"
    auth_algorithm: str = "HS256"
    auth_access_token_expire_minutes: int = 60

    # Input Validation
    max_file_size_mb: int = 100
    max_email_length: int = 100000
    max_query_length: int = 1000
    allowed_file_types: str = "pdf,docx,doc,txt,html,htm,xlsx,xls,csv,png,jpg,jpeg,tif,tiff"

    # Approvals
    require_approval_for_actions: bool = True
    approval_timeout_hours: int = 72

    # Worker
    worker_poll_interval: int = 10
    worker_max_retries: int = 3
    worker_retry_delay: int = 60

    # Agent
    agent_max_iterations: int = 10
    agent_timeout_seconds: int = 300
    enable_reflection: bool = True

    # Observability
    enable_tracing: bool = True
    trace_llm_calls: bool = True
    trace_tool_calls: bool = True

    # Performance
    max_concurrent_jobs: int = 2
    cache_embeddings: bool = True

    def get_watch_folders_list(self) -> List[Path]:
        """Parse watch_folders string into list of Paths."""
        folders = [f.strip() for f in self.watch_folders.split(",")]
        return [Path(f) for f in folders if f]

    def get_allowed_file_types_list(self) -> List[str]:
        """Parse allowed_file_types string into list."""
        types = [t.strip().lower() for t in self.allowed_file_types.split(",")]
        return [t for t in types if t]

    def ensure_directories(self):
        """Create necessary directories if they don't exist."""
        dirs = [
            self.data_dir,
            self.blobs_dir,
            self.indexes_dir,
            self.logs_dir,
            self.data_dir / "watch_folder",
        ]
        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)

    @property
    def max_file_size_bytes(self) -> int:
        """Convert max file size from MB to bytes."""
        return self.max_file_size_mb * 1024 * 1024


# Global settings instance
settings = Settings()
