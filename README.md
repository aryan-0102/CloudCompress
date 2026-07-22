# CloudCompress

> **Fast, local file compression with a cloud-ready architecture.**
> 
> A polished Streamlit front-end for PDF, image, and text compression, backed by a
> standalone FastAPI service – deployable on a single machine or across two separate servers.

---

## What it does

| Format | Strategy |
|--------|----------|
| **PDF** | Page content-stream compression + identical-object deduplication via PyPDF |
| **PNG** | Lossless re-optimisation with configurable Pillow compress levels |
| **JPG / JPEG** | Quality-based recompression with progressive + optimize flags |
| **TXT** | Whitespace normalisation – trailing spaces stripped, consecutive blank lines collapsed |

The frontend keeps a **session-level history** of the last 10 compression runs so you can compare results without leaving the app.

---

## Project layout

```
CloudCompress/
├── backend/                    # Standalone FastAPI compression service
│   ├── api.py                  # REST endpoints (/health, /compress)
│   ├── compression.py          # Core compression logic (PDF / image / text)
│   ├── requirements.txt        # Backend-only dependencies
│   └── __init__.py
│
├── frontend/                   # Standalone Streamlit UI
│   ├── config.py               # Reads BACKEND_URL from environment
│   ├── requirements.txt        # Frontend-only dependencies
│   └── pages/
│       ├── Home.py             # Upload + compress (calls backend API)
│       ├── Dashboard.py        # Session history and metrics
│       ├── About.py            # Architecture explainer
│       └── ForgotPass.py       # Auth placeholder (Phase 3)
│
├── shared/                     # Streamlit UI utilities (used by frontend)
│   ├── ui.py                   # Theme, hero, section title helpers
│   └── state.py                # Session-state management
│
├── tests/
│   └── test_compression.py     # Unit tests for compression logic
│
├── Assets/
│   └── logo.png
│
├── app.py                      # Monolith entry point (single-machine mode)
└── requirements.txt            # Combined deps for monolith / local dev
```

---

## Running the app

### Option A — Monolith (single machine, simplest)

Everything runs in one process. No extra configuration needed.

```bash
# 1. Create & activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install all dependencies
pip install -r requirements.txt

# 3. Start the app
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

### Option B — Decoupled (frontend and backend on separate machines)

#### Machine 1 – Backend API server

```bash
# Clone the repo (or copy the backend/ and shared/ directories)
git clone https://github.com/your-username/CloudCompress.git
cd CloudCompress

python -m venv .venv
source .venv/bin/activate

pip install -r backend/requirements.txt

# Start the API (default port 8000)
uvicorn backend.api:app --host 0.0.0.0 --port 8000

# Or with auto-reload during development:
uvicorn backend.api:app --host 0.0.0.0 --port 8000 --reload
```

Verify the API is running:
```bash
curl http://localhost:8000/health
# → {"status":"ok"}
```

Interactive API docs are available at `http://<server-ip>:8000/docs`.

---

#### Machine 2 – Frontend (Streamlit)

```bash
git clone https://github.com/your-username/CloudCompress.git
cd CloudCompress

python -m venv .venv
source .venv/bin/activate

pip install -r frontend/requirements.txt

# Point the frontend at the backend server
export BACKEND_URL=http://<backend-server-ip>:8000   # Windows: set BACKEND_URL=...

streamlit run app.py
```

> **Tip:** You can also run individual pages directly:
> ```bash
> streamlit run frontend/pages/Home.py
> ```

---

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BACKEND_URL` | `http://localhost:8000` | Base URL of the FastAPI backend (no trailing slash) |
| `CLOUDCOMPRESS_MAX_BYTES` | `209715200` (200 MB) | Maximum file size accepted by the API |
| `CLOUDCOMPRESS_ALLOW_ORIGINS` | `*` | Comma-separated CORS origin allowlist |

---

## API reference

### `GET /health`
```json
{ "status": "ok" }
```

### `GET /supported-types`
```json
{ "types": ["png", "jpg", "jpeg", "pdf", "txt"] }
```

### `POST /compress`

**Form fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | file | ✅ | File to compress |
| `compression_level` | int (1–9) | optional | Aggressiveness; default `5` |

**Response (200 OK):**
```json
{
  "filename": "compressed_report.pdf",
  "mime_type": "application/pdf",
  "file_type": "pdf",
  "original_size": 102400,
  "compressed_size": 81920,
  "reduction_percent": 20.0,
  "data": "<base64-encoded compressed bytes>"
}
```

**Error responses:**

| Code | Meaning |
|------|---------|
| `413` | File exceeds the size limit |
| `415` | Unsupported file extension |
| `422` | Invalid form parameters |

---

## Running the tests

```bash
# From the project root with the venv active
python -m pytest tests/ -v
```

All 4 tests cover PDF, PNG, TXT compression and the unsupported-type error path.

---

## Roadmap

| Phase | Status | Description |
|-------|--------|-------------|
| 1 | ✅ Done | Local Streamlit upload, compress, download |
| 2 | ✅ Done | Dashboard metrics, session history, decoupled API |
| 3 | 🔜 Planned | AWS Lambda compression workers + SQS job queue |
| 4 | 🔜 Planned | DynamoDB tracking, CloudWatch observability |
| 5 | 🔜 Planned | User auth, S3 storage, multi-user dashboard |

---

## Tech stack

| Layer | Technology |
|-------|-----------|
| Frontend UI | [Streamlit](https://streamlit.io) |
| Backend API | [FastAPI](https://fastapi.tiangolo.com) + [Uvicorn](https://www.uvicorn.org) |
| PDF compression | [PyPDF](https://pypdf.readthedocs.io) |
| Image compression | [Pillow](https://pillow.readthedocs.io) |
| Data tables | [pandas](https://pandas.pydata.org) |
| Tests | [pytest](https://pytest.org) |

---

## License

MIT
