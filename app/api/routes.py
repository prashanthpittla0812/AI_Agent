from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.config import settings
from app.core.ingestion import (
    ingest_file,
    list_documents,
    delete_document,
    get_supported_extensions,
)
from app.core.rag_engine import answer_question

router = APIRouter(prefix="/api", tags=["api"])

ALLOWED_EXTENSIONS = get_supported_extensions()


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[dict]


@router.get("/health")
async def health():
    return {"status": "ok", "app": settings.app_name}


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "No filename provided")
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            400,
            f"Unsupported file type: {ext}. Supported: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    save_path = upload_dir / f"{uuid4()}{ext}"
    content = await file.read()
    save_path.write_bytes(content)

    try:
        result = ingest_file(str(save_path), file.filename)
    except Exception as e:
        save_path.unlink(missing_ok=True)
        raise HTTPException(500, str(e))

    return result


@router.get("/documents")
async def list_docs():
    try:
        return {"documents": list_documents()}
    except Exception as e:
        raise HTTPException(500, f"Could not list documents: {e}")


@router.delete("/documents/{doc_id}")
async def remove_document(doc_id: str):
    success = delete_document(doc_id)
    if not success:
        raise HTTPException(404, "Document not found")
    return {"status": "deleted", "doc_id": doc_id}


@router.post("/query", response_model=QueryResponse)
async def query_documents(body: QueryRequest):
    if not body.question.strip():
        raise HTTPException(400, "Question cannot be empty")
    try:
        return answer_question(body.question)
    except Exception as e:
        raise HTTPException(500, f"Could not answer question: {e}")


@router.post("/clear")
async def clear_all():
    from app.storage.vector_store import vector_store as vs
    vs.clear()
    return {"status": "cleared"}


@router.get("/extensions")
async def supported_extensions():
    return {"extensions": ALLOWED_EXTENSIONS}
