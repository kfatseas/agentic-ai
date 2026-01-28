# local-agentic-services

**A local-first agent platform for small businesses: ingest docs + emails, search with citations, draft actions with approval.**

## Overview

local-agentic-services is a privacy-focused, locally-hosted agentic AI platform designed for small businesses. It combines document management, email processing, and AI-powered assistance without requiring cloud services or external API calls.

### Key Features

- **Document Intelligence**: Ingest PDFs, DOCX, HTML, spreadsheets with OCR support
- **Email Concierge**: Automatically triage emails, draft replies, suggest actions
- **RAG Search**: Search documents with citations and source tracking
- **Contract Analysis**: Find specific clauses in contracts and policies
- **Human-in-the-Loop**: All actions require approval before execution
- **Local-First**: All processing happens on your machine using local LLMs

## Architecture

### Components

- **API Server** (FastAPI): REST endpoints, web UI hosting
- **Worker**: Background jobs for ingestion, OCR, agent runs
- **Web UI**: Simple interface for inbox, approvals, search, traces
- **Data Stores**: SQLite for metadata, local file storage for documents

### Tech Stack

- Python 3.10+
- FastAPI + Uvicorn
- SQLModel/SQLAlchemy
- LangGraph-style orchestration
- llama.cpp for local inference
- sentence-transformers for embeddings
- Tesseract OCR
- SQLite with vector extension

## Non-Goals

- Multi-tenant SaaS
- External cloud LLM/embeddings
- Autonomous actions without approval
- Complex knowledge graphs

## Getting Started

### Prerequisites

- Python 3.10 or higher
- Windows (primary target, Docker optional for other platforms)
- Tesseract OCR (see `scripts/install_ocr_windows.md`)
- llama.cpp compatible GGUF model

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd local-agentic-services
```

2. Install dependencies:
```powershell
pip install -e .
```

3. Configure environment:
```powershell
cp .env.example .env
# Edit .env with your settings
```

4. Initialize database:
```powershell
python scripts/init_db.py
```

5. Download a local LLM model (GGUF format) and update `.env` with the path

### Running the Services

Start the API server:
```powershell
.\scripts\run_api.ps1
```

Start the worker (in another terminal):
```powershell
.\scripts\run_worker.ps1
```

Access the web UI at `http://localhost:8000`

## Usage

### Document Ingestion

1. Configure folder watch paths in Settings
2. Drop documents into watched folders
3. Worker automatically processes and indexes them
4. Search via the Document Search interface

### Email Processing

1. Connect Gmail account via OAuth (see `scripts/gmail_oauth_setup.md`)
2. Configure polling interval in Settings
3. View incoming emails in Inbox
4. Click "Run Concierge" to get AI suggestions
5. Review and approve suggested actions

### Document Search

1. Enter query in search box
2. View results with citations
3. Click to open Document Viewer
4. See highlighted source chunks

### Approvals

1. View pending approvals in Approvals Queue
2. Review rationale and proposed action
3. Approve or reject
4. System executes approved actions

## Agent Graphs

### Email Concierge
- Triages incoming emails
- Drafts replies with citations
- Suggests labels and tasks
- Creates approval requests for actions

### Document Oracle (RAG)
- Answers questions from your document library
- Provides citations and sources
- Supports filters and date ranges

### Clause Finder
- Finds specific clauses in contracts
- Returns exact text with page numbers
- Minimal hallucination

### Inbox to Knowledge
- Converts important emails to indexed knowledge
- Processes attachments automatically
- Creates searchable archive

## Project Structure

```
local-agentic-services/
├── apps/
│   ├── api/          # FastAPI server and web UI
│   └── worker/       # Background job processor
├── core/
│   ├── agents/       # Agent graphs and tools
│   ├── connectors/   # Gmail, filesystem, OCR, parsers
│   ├── embeddings/   # Local embedding models
│   ├── llm/          # llama.cpp runtime
│   ├── retrieval/    # Chunking, vector store, citations
│   ├── security/     # Guardrails and policies
│   └── storage/      # Database models and migrations
├── data/
│   ├── blobs/        # Original files
│   ├── indexes/      # Vector indexes
│   └── logs/         # Application logs
├── scripts/          # Setup and run scripts
└── tests/            # Unit and integration tests
```

## Development

### Running Tests

```powershell
pytest tests/
```

### Adding a New Agent Graph

1. Create graph in `core/agents/graphs/`
2. Define state schema in `core/agents/state.py`
3. Register tools in `core/agents/tools/tool_registry.py`
4. Add evaluation in `core/agents/evals/`
5. Create endpoint in `apps/api/routers/agents.py`

### Adding a New Document Parser

1. Create parser in `core/connectors/parsers/`
2. Register MIME type in ingestion pipeline
3. Add tests

## Security & Privacy

- All data stays local
- No external API calls
- Human approval required for all actions
- Input validation and size limits
- Output redaction for sensitive data
- Audit trail for all agent actions

## Guardrails

- Input: Size limits, file type allowlist, prompt injection detection
- Tool: Least privilege, approval requirements
- Output: Citation requirements, conservative drafting

## Configuration

See `.env.example` for all configuration options:

- Database paths
- LLM model settings
- Embedding model
- OCR settings
- Gmail OAuth
- Folder watch paths
- Approval policies

## Troubleshooting

### OCR not working
- Ensure Tesseract is installed (see `scripts/install_ocr_windows.md`)
- Check TESSDATA_PREFIX environment variable

### LLM errors
- Verify model path in `.env`
- Check model format (must be GGUF)
- Ensure sufficient RAM for model

### Gmail connection failed
- Complete OAuth setup (see `scripts/gmail_oauth_setup.md`)
- Check credentials.json path
- Verify API permissions in Google Cloud Console

## Roadmap

- [ ] Multi-language support for OCR
- [ ] GraphRAG for complex queries
- [ ] Docker Compose setup
- [ ] PostgreSQL option for larger deployments
- [ ] Qdrant integration
- [ ] BM25 + hybrid search
- [ ] Reranking models
- [ ] More agent graphs
- [ ] Client profile templates

## License

[Your License Here]

## Contributing

Contributions welcome! Please read CONTRIBUTING.md first.

## Support

For issues and questions, please open a GitHub issue.
