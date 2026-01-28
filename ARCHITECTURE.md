# System Architecture

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                          User Interface                         │
│  (Web Browser / API Clients / PowerShell Scripts)              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP/REST
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API Server (FastAPI)                       │
│ ┌─────────────┐ ┌──────────┐ ┌──────────┐ ┌─────────────────┐ │
│ │   Health    │ │  Inbox   │ │   Docs   │ │   Approvals     │ │
│ │   Router    │ │  Router  │ │  Router  │ │    Router       │ │
│ └─────────────┘ └──────────┘ └──────────┘ └─────────────────┘ │
│ ┌─────────────┐ ┌──────────┐ ┌──────────┐                     │
│ │   Agents    │ │  Traces  │ │ Settings │                     │
│ │   Router    │ │  Router  │ │  Router  │                     │
│ └─────────────┘ └──────────┘ └──────────┘                     │
└────────────────────────┬────────────────────────────────────────┘
                         │
            ┌────────────┴────────────┐
            │                         │
            ▼                         ▼
┌─────────────────────┐   ┌──────────────────────┐
│   Core Services     │   │  Worker (Background) │
│                     │   │                      │
│ • Agents            │   │ • Folder Watcher     │
│ • Retrieval (RAG)   │   │ • Gmail Poller       │
│ • LLM Runtime       │   │ • Agent Runner       │
│ • Embeddings        │   │ • Reindexing         │
│ • Security          │   │                      │
└──────┬──────────────┘   └──────────┬───────────┘
       │                             │
       │                             │
       ▼                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Storage Layer                            │
│ ┌───────────────────┐  ┌──────────────────┐  ┌───────────────┐│
│ │   SQLite DB       │  │  Vector Store    │  │  Blob Storage ││
│ │                   │  │  (SQLite)        │  │  (Files)      ││
│ │ • Documents       │  │                  │  │               ││
│ │ • Emails          │  │ • Embeddings     │  │ • PDFs        ││
│ │ • Approvals       │  │ • Cosine Search  │  │ • DOCX        ││
│ │ • Tasks           │  │                  │  │ • Images      ││
│ │ • Traces          │  │                  │  │               ││
│ └───────────────────┘  └──────────────────┘  └───────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### 1. Document Ingestion Flow

```
┌──────────────┐
│  New File    │
│  Dropped     │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│ Filesystem       │
│ Watcher (Worker) │
└──────┬───────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Ingestion Pipeline                           │
│ 1. Detect MIME type                          │
│ 2. Parse (PDF/DOCX/HTML/XLSX/Image)         │
│ 3. OCR if needed                             │
│ 4. Save to blob storage                      │
│ 5. Chunk text                                │
│ 6. Generate embeddings (batch)              │
│ 7. Store in vector DB                        │
│ 8. Save metadata to SQLite                   │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────┐
│ Document ready   │
│ for search!      │
└──────────────────┘
```

### 2. RAG Query Flow

```
┌──────────────┐
│ User Query   │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│ QueryPipeline    │
│ 1. Embed query   │
└──────┬───────────┘
       │
       ▼
┌──────────────────────┐
│ Vector Store Search  │
│ (Cosine similarity)  │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Retrieve Top K       │
│ chunks               │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Build Citations      │
│ (doc + page refs)    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Format Context       │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ LLM Generation       │
│ (with citations)     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Return Answer +      │
│ Sources              │
└──────────────────────┘
```

### 3. Email Concierge Flow

```
┌──────────────┐
│ New Email    │
│ Arrives      │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│ Gmail Poller     │
│ (Worker)         │
└──────┬───────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Email Concierge Agent Graph                  │
│ ┌────────────────────────────────────────┐   │
│ │ 1. Load Email                          │   │
│ └────────────┬───────────────────────────┘   │
│              ▼                                │
│ ┌────────────────────────────────────────┐   │
│ │ 2. Route (LLM Classification)          │   │
│ │    → sales/support/invoice/etc         │   │
│ └────────────┬───────────────────────────┘   │
│              ▼                                │
│ ┌────────────────────────────────────────┐   │
│ │ 3. Retrieve Context (if info_request)  │   │
│ │    → Search documents                  │   │
│ └────────────┬───────────────────────────┘   │
│              ▼                                │
│ ┌────────────────────────────────────────┐   │
│ │ 4. Draft Reply (LLM + Context)         │   │
│ └────────────┬───────────────────────────┘   │
│              ▼                                │
│ ┌────────────────────────────────────────┐   │
│ │ 5. Reflection (Critic reviews draft)   │   │
│ └────────────┬───────────────────────────┘   │
│              ▼                                │
│ ┌────────────────────────────────────────┐   │
│ │ 6. Propose Actions                     │   │
│ │    • Labels                            │   │
│ │    • Tasks                             │   │
│ │    • File attachments                  │   │
│ └────────────┬───────────────────────────┘   │
│              ▼                                │
│ ┌────────────────────────────────────────┐   │
│ │ 7. Create Approval Requests (HITL)     │   │
│ └────────────┬───────────────────────────┘   │
│              ▼                                │
│ ┌────────────────────────────────────────┐   │
│ │ 8. Save to DB                          │   │
│ └────────────────────────────────────────┘   │
└───────────────────────────────────────────────┘
       │
       ▼
┌──────────────────┐
│ User reviews in  │
│ Approval Queue   │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│ Approve/Reject   │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│ Execute action   │
│ (if approved)    │
└──────────────────┘
```

### 4. Approval Workflow

```
┌─────────────────┐
│ Agent wants to  │
│ take action     │
└────────┬────────┘
         │
         ▼
┌────────────────────────────┐
│ Check Security Policy      │
│ • Risk level               │
│ • Required permissions     │
│ • Approval requirement     │
└────────┬───────────────────┘
         │
         ▼
    ┌────┴────┐
    │ High    │
    │ Risk?   │
    └────┬────┘
         │
    ┌────┴────────┐
    │             │
   YES           NO
    │             │
    ▼             ▼
┌─────────────┐ ┌──────────────┐
│ Create      │ │ Execute      │
│ Approval    │ │ immediately  │
│ Request     │ │              │
└─────┬───────┘ └──────────────┘
      │
      ▼
┌─────────────────┐
│ Human reviews   │
│ in UI           │
└─────┬───────────┘
      │
      ▼
┌─────────────────┐
│ Decision        │
└─────┬───────────┘
      │
 ┌────┴──────┐
 │           │
Approve    Reject
 │           │
 ▼           ▼
┌──────┐  ┌────────┐
│ Run  │  │ Cancel │
│ Tool │  │        │
└──────┘  └────────┘
```

## Module Dependencies

```
┌─────────────────────────────────────────────────────────┐
│                      apps/api/                          │
│                     (FastAPI App)                       │
└────────────┬────────────────────────────────────────────┘
             │
             │ imports
             ▼
┌─────────────────────────────────────────────────────────┐
│                        core/                            │
│ ┌─────────┐  ┌─────────┐  ┌──────────┐  ┌──────────┐  │
│ │ agents  │  │   llm   │  │embeddings│  │retrieval │  │
│ └────┬────┘  └────┬────┘  └────┬─────┘  └────┬─────┘  │
│      │            │            │             │        │
│      └────────┬───┴────────────┴─────────────┘        │
│               │                                        │
│      ┌────────▼─────────┐  ┌──────────┐              │
│      │   connectors     │  │ security │              │
│      │ • parsers        │  │ • policies│              │
│      │ • gmail          │  │ • redaction│             │
│      │ • filesystem     │  └──────────┘              │
│      │ • ocr            │                             │
│      └──────────────────┘                             │
│               │                                        │
│      ┌────────▼─────────┐                             │
│      │    storage       │                             │
│      │ • models         │                             │
│      │ • db             │                             │
│      └──────────────────┘                             │
└─────────────────────────────────────────────────────────┘
             │
             │ uses
             ▼
┌─────────────────────────────────────────────────────────┐
│                   config + logging                      │
└─────────────────────────────────────────────────────────┘
```

## Security Architecture

```
┌──────────────────────────────────────────────────────┐
│              Input Validation Layer                  │
│ • File size limits                                   │
│ • MIME type allowlist                                │
│ • Content sanitization                               │
│ • Prompt injection detection                         │
└────────────┬─────────────────────────────────────────┘
             │
             ▼
┌──────────────────────────────────────────────────────┐
│              Tool Execution Layer                    │
│ ┌────────────────────────────────────────────────┐   │
│ │ Security Policy Check                          │   │
│ │ • Risk level (read_only/low/high)             │   │
│ │ • Required permissions                         │   │
│ │ • Approval requirement                         │   │
│ └────────────┬───────────────────────────────────┘   │
│              │                                        │
│     ┌────────┴────────┐                              │
│     │                 │                              │
│  Approved?          No                               │
│     │               │                                │
│    Yes              ▼                                │
│     │          ┌─────────────┐                       │
│     │          │ Block + Log │                       │
│     │          └─────────────┘                       │
│     ▼                                                │
│ ┌────────────────┐                                   │
│ │ Execute Tool   │                                   │
│ └────────────────┘                                   │
└──────────────────────────────────────────────────────┘
             │
             ▼
┌──────────────────────────────────────────────────────┐
│              Output Guardrails                       │
│ • PII redaction in logs                              │
│ • Citation requirements for RAG                      │
│ • Conservative language in drafts                    │
│ • Structured error messages                          │
└──────────────────────────────────────────────────────┘
             │
             ▼
┌──────────────────────────────────────────────────────┐
│              Audit Trail                             │
│ • All agent runs logged                              │
│ • All tool calls traced                              │
│ • All approvals recorded                             │
│ • Timestamps + user attribution                      │
└──────────────────────────────────────────────────────┘
```

## Observability Stack

```
┌──────────────────────────────────────────────────────┐
│              Application Logging                     │
│ • Structured logs (JSON-friendly)                    │
│ • Log levels (DEBUG/INFO/WARNING/ERROR)              │
│ • File + Console output                              │
│ • Colored terminal output                            │
└────────────┬─────────────────────────────────────────┘
             │
             ▼
┌──────────────────────────────────────────────────────┐
│              Agent Tracing                           │
│ ┌────────────────────────────────────────────────┐   │
│ │ AgentRun                                       │   │
│ │ • graph_name, status, timing                   │   │
│ │ • input_json, output_json                      │   │
│ └────────────┬───────────────────────────────────┘   │
│              │                                        │
│              │ has many                               │
│              ▼                                        │
│ ┌────────────────────────────────────────────────┐   │
│ │ AgentEvent                                     │   │
│ │ • type (llm_call/tool_call/routing/etc)       │   │
│ │ • timestamp                                    │   │
│ │ • content_json (redacted)                      │   │
│ └────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────┘
             │
             ▼
┌──────────────────────────────────────────────────────┐
│              Traces API                              │
│ GET /api/traces                                      │
│ GET /api/traces/{run_id}                             │
│                                                      │
│ Returns full timeline of agent execution            │
└──────────────────────────────────────────────────────┘
```

## Deployment Options

### Option 1: Single Machine (Default)

```
┌─────────────────────────────────────┐
│         Windows Machine             │
│                                     │
│ ┌─────────────────┐                 │
│ │ Terminal 1      │                 │
│ │ API Server      │                 │
│ │ (port 8000)     │                 │
│ └─────────────────┘                 │
│                                     │
│ ┌─────────────────┐                 │
│ │ Terminal 2      │                 │
│ │ Worker          │                 │
│ └─────────────────┘                 │
│                                     │
│ data/                               │
│ ├── app.db                          │
│ ├── vectors.db                      │
│ └── blobs/                          │
└─────────────────────────────────────┘
```

### Option 2: Multi-Process (Production)

```
┌─────────────────────────────────────┐
│         Production Server           │
│                                     │
│ ┌─────────────────┐                 │
│ │ Uvicorn         │                 │
│ │ (multiple       │                 │
│ │  workers)       │                 │
│ └─────────────────┘                 │
│                                     │
│ ┌─────────────────┐                 │
│ │ Worker Pool     │                 │
│ │ (multiple       │                 │
│ │  instances)     │                 │
│ └─────────────────┘                 │
│                                     │
│ ┌─────────────────┐                 │
│ │ PostgreSQL      │ (optional)      │
│ │ + pgvector      │                 │
│ └─────────────────┘                 │
└─────────────────────────────────────┘
```

## Performance Characteristics

| Operation                 | Latency      | Throughput    | Notes                    |
|---------------------------|--------------|---------------|--------------------------|
| Vector search (10k docs)  | 50-100ms     | 10-20 qps     | Brute force, CPU-bound   |
| LLM generation            | 2-10s        | 10-50 tok/s   | Model & hardware dependent|
| Embedding (batch=32)      | 500ms-2s     | 100 docs/s    | CPU-bound                |
| PDF parsing               | 100-500ms    | 10-20 docs/s  | Size dependent           |
| OCR (per page)            | 1-3s         | 20-60 pages/m | CPU-bound, DPI dependent |
| Database query            | 1-10ms       | 100s qps      | SQLite, indexed          |

---

This architecture provides:
- ✅ Local-first privacy
- ✅ Human-in-the-loop safety
- ✅ Full observability
- ✅ Extensible tool system
- ✅ Production-ready foundations
