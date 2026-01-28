# Quick Start Guide

Get your local-agentic-services platform running in minutes!

## Prerequisites

- Python 3.10 or higher
- Windows 10/11 (primary platform)
- 8GB RAM minimum (16GB recommended for larger models)
- 10GB free disk space

## Installation

### 1. Clone or Download the Repository

```powershell
cd d:\
git clone <your-repo-url> agentic-ai
cd agentic-ai
```

### 2. Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -e .
```

For development:
```powershell
pip install -e ".[dev]"
```

### 4. Download a Local LLM Model

You need a GGUF format model. Recommended options:

**Option A: Mistral 7B (Recommended)**
- Download from: https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF
- Get: `mistral-7b-instruct-v0.2.Q4_K_M.gguf` (~4GB)
- Place in: `./models/`

**Option B: Llama 2 7B**
- Download from: https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF
- Get: `llama-2-7b-chat.Q4_K_M.gguf`
- Place in: `./models/`

### 5. Configure Environment

```powershell
cp .env.example .env
```

Edit `.env` and update:
```
LLM_MODEL_PATH=./models/mistral-7b-instruct-v0.2.Q4_K_M.gguf
```

### 6. Install Tesseract OCR (Optional but Recommended)

See: [scripts/install_ocr_windows.md](scripts/install_ocr_windows.md)

If skipping OCR for now, set in `.env`:
```
OCR_ENABLED=false
```

### 7. Initialize Database

```powershell
python scripts/init_db.py
```

## Running the Services

### Start API Server

In terminal 1:
```powershell
.\scripts\run_api.ps1
```

Or manually:
```powershell
python -m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000 --reload
```

API will be available at: http://localhost:8000

### Start Worker (Optional)

In terminal 2:
```powershell
.\scripts\run_worker.ps1
```

Or manually:
```powershell
python apps\worker\worker.py
```

## First Steps

### 1. Check Health

```powershell
curl http://localhost:8000/api/health
```

### 2. View API Documentation

Open in browser: http://localhost:8000/docs

### 3. Test Document Search

```powershell
# Add a test document first (manually or via folder watch)
# Then search:
curl -X POST http://localhost:8000/api/docs/search \
  -H "Content-Type: application/json" \
  -d '{"query": "your search query", "top_k": 5}'
```

### 4. Enable Gmail (Optional)

Follow: [scripts/gmail_oauth_setup.md](scripts/gmail_oauth_setup.md)

## Project Structure Quick Reference

```
local-agentic-services/
├── apps/
│   ├── api/              # FastAPI REST API
│   └── worker/           # Background job processor
├── core/
│   ├── agents/           # Agent graphs and tools
│   ├── connectors/       # Gmail, file parsers, OCR
│   ├── embeddings/       # Local embedding models
│   ├── llm/              # LLM runtime & prompts
│   ├── retrieval/        # RAG pipeline
│   ├── security/         # Guardrails
│   └── storage/          # Database models
├── data/
│   ├── blobs/            # Document storage
│   ├── indexes/          # Vector indexes
│   ├── logs/             # Application logs
│   └── watch_folder/     # Drop files here for auto-ingest
├── scripts/              # Setup and run scripts
└── tests/                # Test suites
```

## Key Features to Try

### Document Ingestion

Drop a PDF into `data/watch_folder/` and the worker will:
1. Parse the text
2. Run OCR if needed
3. Chunk into passages
4. Generate embeddings
5. Index for search

### Document Search with Citations

```python
import httpx

response = httpx.post(
    "http://localhost:8000/api/docs/search",
    json={"query": "What is the cancellation policy?", "top_k": 5}
)
print(response.json())
```

### Email Processing (when Gmail is connected)

1. Connect Gmail via OAuth
2. Worker polls for new emails
3. View in inbox: `GET /api/inbox`
4. Run email concierge: `POST /api/agents/email_concierge/run`
5. Review suggestions
6. Approve actions: `POST /api/approvals/{id}/approve`

## Customization

### Adjust Chunk Size

In `.env`:
```
CHUNK_SIZE=800
CHUNK_OVERLAP=150
```

### Change LLM Temperature

In `.env`:
```
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2048
```

### Add Watched Folders

In `.env`:
```
WATCH_FOLDERS=./data/watch_folder,D:\Documents\Contracts,D:\Inbox
```

### Increase Vector Search Results

In `.env`:
```
VECTOR_TOP_K=20
```

## Troubleshooting

### "ModuleNotFoundError"

Activate virtual environment:
```powershell
.\venv\Scripts\Activate.ps1
```

### "Failed to load LLM"

- Check model path in `.env`
- Verify GGUF file exists
- Ensure enough RAM (try a smaller quantized model)

### "Database is locked"

- Stop all running instances
- Delete `data/app.db-shm` and `data/app.db-wal` files
- Restart

### OCR Not Working

- Install Tesseract: [scripts/install_ocr_windows.md](scripts/install_ocr_windows.md)
- Check `TESSERACT_PATH` in `.env`
- Or disable: `OCR_ENABLED=false`

### Slow Embeddings

- Reduce batch size: `EMBEDDING_BATCH_SIZE=16`
- Use smaller model in `.env`: `EMBEDDING_MODEL=all-MiniLM-L6-v2`

## Next Steps

1. **Test the RAG pipeline**: Drop documents and search
2. **Configure Gmail**: Connect your inbox
3. **Explore API endpoints**: http://localhost:8000/docs
4. **Review traces**: `GET /api/traces` to see agent runs
5. **Customize prompts**: Edit files in `core/llm/prompts/`
6. **Add evaluation sets**: Create golden Q&A pairs in `core/agents/evals/`

## Development

### Run Tests

```powershell
pytest
```

### Code Formatting

```powershell
black .
ruff check .
```

### Type Checking

```powershell
mypy core/ apps/
```

## Support

- Documentation: [README.md](README.md)
- Issues: GitHub Issues
- Discussions: GitHub Discussions

## Security Note

This is a **local-first** platform:
- All data stays on your machine
- No external API calls (LLM runs locally)
- You control all access and approvals
- Review security settings in `core/security/policies.py`

---

Happy building! 🚀
