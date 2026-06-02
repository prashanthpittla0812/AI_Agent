# AI Knowledge Assistant

A RAG-based AI assistant that ingests text documents, PDFs, images, and audio files, and answers questions over their content with source citations.

## Architecture

```
                    ┌─────────────┐
                    │   FastAPI    │
                    │   Backend    │
                    └──────┬──────┘
         ┌─────────────────┼──────────────────┐
         ▼                 ▼                  ▼
   ┌──────────┐    ┌────────────┐    ┌──────────────┐
   │Ingestion │    │  RAG Engine│    │  API Routes  │
   └────┬─────┘    └─────┬──────┘    └──────────────┘
        │                │
   ┌────┴─────┐    ┌─────┴──────┐
   │Processors│    │ChromaDB    │
   ├──────────┤    │(VectorStore)│
   │ Text     │    └────────────┘
   │ OCR      │
   │ ASR      │
   └──────────┘
```

## Features

- **RAG Pipeline**: LangChain-based retrieval-augmented generation with modular retrievers, embedding models, and LLM providers
- **OCR**: Image text extraction (PNG, JPG, JPEG, WEBP) and PDF text/scanned PDF extraction via EasyOCR
- **ASR**: Audio transcription (MP3, WAV, M4A, WEBM) via faster-whisper
- **Vector Storage**: ChromaDB for local embedding storage with metadata
- **Web UI**: Single-page application for uploading files, managing documents, and asking questions
- **Deduplication**: MD5-based file hash checking to avoid re-indexing duplicates

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/download) — for local LLM and embeddings
- [Poppler](https://github.com/oschwartz10612/poppler-windows/releases/) (for PDF image conversion) — add `bin/` to PATH
- [FFmpeg](https://ffmpeg.org/download.html) (for audio processing) — add to PATH or use `ffmpeg` available in shell

## Setup

```bash
# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Pull Ollama models (default)
ollama pull llama3.2:1b
ollama pull nomic-embed-text
ollama serve

# 4. Configure environment
cp .env.example .env
# Edit .env to change providers or models if needed

# 5. Run the application
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000 in your browser.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `ollama` | LLM provider (`ollama`, `openai`, `anthropic`) |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `llama3.2:1b` | Ollama chat model |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model name |
| `ANTHROPIC_API_KEY` | — | Anthropic API key |
| `ANTHROPIC_MODEL` | `claude-3-haiku-20240307` | Anthropic model name |
| `EMBEDDINGS_PROVIDER` | `ollama` | Embeddings provider (`ollama`, `openai`, `huggingface`) |
| `OLLAMA_EMBEDDING_MODEL` | `nomic-embed-text` | Ollama embedding model |
| `EMBEDDING_MODEL` | `nomic-embed-text` | Generic embedding model name (used by openai/huggingface) |
| `OCR_PROVIDER` | `pytesseract` | OCR engine |
| `OCR_LANGUAGES` | `en` | Comma-separated OCR language codes |
| `ASR_PROVIDER` | `faster_whisper` | ASR engine |
| `WHISPER_MODEL_SIZE` | `base` | Whisper model size (`tiny`, `base`, `small`, `medium`, `large`) |
| `CHUNK_SIZE` | `1000` | Text chunk size for indexing |
| `CHUNK_OVERLAP` | `200` | Chunk overlap |
| `RETRIEVAL_K` | `4` | Number of chunks to retrieve |

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/extensions` | List supported file extensions |
| `POST` | `/api/upload` | Upload and ingest a file |
| `GET` | `/api/documents` | List indexed documents |
| `DELETE` | `/api/documents/{id}` | Delete a document |
| `POST` | `/api/query` | Ask a question (`{"question": "..."}`) |
| `POST` | `/api/clear` | Clear all indexed documents |

## Testing

```bash
pytest -v
```

## Project Structure

```
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Settings via pydantic-settings
│   ├── api/routes.py        # API endpoints
│   ├── core/
│   │   ├── ingestion.py     # File ingestion orchestration
│   │   └── rag_engine.py    # RAG pipeline (retrieval + generation)
│   ├── processors/
│   │   ├── base.py          # Abstract processor interface
│   │   ├── text.py          # Text file processor
│   │   ├── ocr.py           # OCR processor (images + PDFs)
│   │   └── audio.py         # Audio transcription processor
│   ├── storage/
│   │   └── vector_store.py  # ChromaDB vector store manager
│   └── static/
│       └── index.html       # Web UI
├── tests/
│   ├── test_processors.py
│   ├── test_ingestion.py
│   ├── test_vector_store.py
│   └── test_api.py
├── uploads/                 # Uploaded files (gitignored)
├── chroma_db/               # Vector store data (gitignored)
├── .env.example
├── pyproject.toml
└── requirements.txt
```

## Limitations

- OCR and ASR models are downloaded on first use (slow initial load)
- EasyOCR and faster-whisper require significant disk space for model files
- GPU acceleration is disabled by default for broader compatibility; set `gpu=True` in processors for CUDA
