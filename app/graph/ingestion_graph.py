import uuid
from datetime import datetime, timezone
from typing import Literal

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.graph import StateGraph, END

from app.config import settings
from app.graph.state import IngestionState
from app.storage.vector_store import vector_store
from app.processors.text import TextProcessor
from app.processors.ocr import OCRProcessor
from app.processors.audio import AudioProcessor
from app.core.file_utils import detect_file_type


def compute_hash(state: IngestionState) -> dict:
    file_hash = vector_store.compute_file_hash(state["file_path"])
    existing_doc = vector_store.get_document_by_hash(file_hash)
    if existing_doc:
        return {
            "file_hash": file_hash,
            "skipped": True,
            "result": {
                "status": "skipped",
                "message": "File already indexed",
                "file_hash": file_hash,
                "doc_id": existing_doc["id"],
                "filename": existing_doc["filename"],
                "file_type": existing_doc["file_type"],
                "chunks": existing_doc["chunks"],
            },
        }
    return {"file_hash": file_hash, "skipped": False}


def check_skip(state: IngestionState) -> Literal["skip", "continue"]:
    return "skip" if state.get("skipped", False) else "continue"


def detect_processor(state: IngestionState) -> dict:
    filename = state["original_filename"]
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    ext = f".{ext}"

    if ext in TextProcessor.SUPPORTED_EXTENSIONS:
        return {"processor_type": "text"}
    if ext in OCRProcessor.SUPPORTED_EXTENSIONS:
        return {"processor_type": "ocr"}
    if ext in AudioProcessor.SUPPORTED_EXTENSIONS:
        return {"processor_type": "audio"}
    return {"error": f"No processor found for file: {filename}"}


def check_processor(state: IngestionState) -> Literal["error", "extract"]:
    if state.get("error"):
        return "error"
    return "extract"


def extract_text(state: IngestionState) -> dict:
    ptype = state["processor_type"]
    file_path = state["file_path"]

    if ptype == "text":
        processor = TextProcessor()
    elif ptype == "ocr":
        processor = OCRProcessor()
    elif ptype == "audio":
        processor = AudioProcessor()
    else:
        return {"error": f"Unknown processor type: {ptype}"}

    try:
        text = processor.process(file_path)
        if not text.strip():
            return {"error": "No text could be extracted from the file"}
        return {"extracted_text": text, "error": None}
    except Exception as e:
        return {"error": str(e)}


def check_extraction(state: IngestionState) -> Literal["error", "chunk"]:
    if state.get("error"):
        return "error"
    text = state.get("extracted_text", "")
    if not text.strip():
        return "error"
    return "chunk"


def chunk_text(state: IngestionState) -> dict:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    chunks = text_splitter.split_text(state["extracted_text"])
    return {"chunks": chunks}


def create_documents(state: IngestionState) -> dict:
    doc_id = str(uuid.uuid4())
    file_type = detect_file_type(state["original_filename"])
    chunks = state["chunks"]

    documents = []
    for i, chunk in enumerate(chunks):
        meta = {
            "doc_id": doc_id,
            "filename": state["original_filename"],
            "file_hash": state["file_hash"],
            "file_type": file_type,
            "chunk_index": i,
            "chunks": len(chunks),
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        }
        documents.append(Document(page_content=chunk, metadata=meta))

    return {"documents": documents}


def store_embeddings(state: IngestionState) -> dict:
    vector_store.add_documents(state["documents"])
    return {
        "result": {
            "status": "success",
            "doc_id": state["documents"][0].metadata["doc_id"],
            "filename": state["original_filename"],
            "file_type": state["documents"][0].metadata["file_type"],
            "chunks": len(state["documents"]),
            "file_hash": state["file_hash"],
        }
    }


def error_handler(state: IngestionState) -> dict:
    return {
        "result": {
            "status": "error",
            "message": state.get("error", "Unknown error"),
        }
    }


def build_ingestion_graph() -> StateGraph:
    graph = StateGraph(IngestionState)

    graph.add_node("compute_hash", compute_hash)
    graph.add_node("detect_processor", detect_processor)
    graph.add_node("extract_text", extract_text)
    graph.add_node("chunk_text", chunk_text)
    graph.add_node("create_documents", create_documents)
    graph.add_node("store_embeddings", store_embeddings)
    graph.add_node("error_handler", error_handler)

    graph.set_entry_point("compute_hash")

    graph.add_conditional_edges(
        "compute_hash",
        check_skip,
        {
            "skip": END,
            "continue": "detect_processor",
        },
    )

    graph.add_conditional_edges(
        "detect_processor",
        check_processor,
        {
            "error": "error_handler",
            "extract": "extract_text",
        },
    )

    graph.add_conditional_edges(
        "extract_text",
        check_extraction,
        {
            "error": "error_handler",
            "chunk": "chunk_text",
        },
    )

    graph.add_edge("chunk_text", "create_documents")
    graph.add_edge("create_documents", "store_embeddings")
    graph.add_edge("store_embeddings", END)
    graph.add_edge("error_handler", END)

    return graph.compile()


ingestion_graph = build_ingestion_graph()
