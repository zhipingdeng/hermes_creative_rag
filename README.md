# Creative RAG - Multi-modal RAG System

A multi-modal Retrieval-Augmented Generation (RAG) system supporting text, PDF, and image documents.

## Features

- 📄 Multi-modal document parsing (text, PDF, images with OCR)
- 🔍 Async vector search with FAISS
- 💬 Conversational AI with context
- 🚀 FastAPI async web API
- 💾 SQLAlchemy async database
- ⚙️ Configurable via .env

## Quick Start

### 1. Create conda environment

```bash
conda create -n creative_rag python=3.11 -y
conda activate creative_rag
```

### 2. Install dependencies

```bash
pip install -e .
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Run the server

```bash
python main.py
```

API docs at http://localhost:8000/docs

## API Endpoints

- `GET /health` - Health check
- `POST /api/documents/upload` - Upload document
- `GET /api/documents/` - List documents
- `POST /api/search` - Search documents
- `POST /api/chat` - Chat with AI

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run with coverage
pytest --cov=src tests/
```

## Project Structure

```
hermes_creative_rag/
├── src/
│   ├── api/
│   │   ├── app.py
│   │   └── routes/
│   │       ├── documents.py
│   │       ├── search.py
│   │       └── chat.py
│   ├── config/
│   │   └── settings.py
│   ├── database/
│   │   ├── models.py
│   │   └── connection.py
│   ├── parsers/
│   │   ├── base.py
│   │   ├── pdf_parser.py
│   │   ├── image_parser.py
│   │   ├── text_parser.py
│   │   └── factory.py
│   └── vectorstore/
│       └── faiss_store.py
├── tests/
│   ├── unit/
│   │   ├── test_database.py
│   │   ├── test_parsers.py
│   │   ├── test_vectorstore.py
│   │   ├── test_api.py
│   │   └── test_config.py
│   └── integration/
├── main.py
├── pyproject.toml
├── .env.example
└── .gitignore
```

## Configuration

All configuration is done via environment variables or `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_MODEL_NAME` | LLM model name | `gpt-4o` |
| `LLM_API_KEY` | LLM API key | - |
| `LLM_BASE_URL` | LLM API base URL | `https://api.openai.com/v1` |
| `EMBEDDING_MODEL_NAME` | Embedding model | `all-MiniLM-L6-v2` |
| `EMBEDDING_DEVICE` | Embedding device | `cpu` |
| `DATABASE_URL` | Database URL | `sqlite+aiosqlite:///./data/creative_rag.db` |
| `APP_HOST` | Server host | `0.0.0.0` |
| `APP_PORT` | Server port | `8000` |
| `DEBUG` | Debug mode | `false` |

## Supported File Types

- **Text**: `.txt`, `.md`
- **PDF**: `.pdf` (with table extraction)
- **Images**: `.png`, `.jpg`, `.jpeg` (with OCR)

## License

MIT
