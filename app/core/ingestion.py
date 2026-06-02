
from app.graph.state import IngestionState
from app.graph.ingestion_graph import ingestion_graph
from app.core.file_utils import TextProcessor, OCRProcessor, AudioProcessor


def ingest_file(file_path: str, original_filename: str) -> dict:
    state: IngestionState = {
        "file_path": file_path,
        "original_filename": original_filename,
        "file_hash": "",
        "processor_type": "",
        "extracted_text": "",
        "chunks": [],
        "documents": [],
        "result": {},
        "error": None,
        "skipped": False,
    }
    result = ingestion_graph.invoke(state)
    return result.get("result", {"status": "error", "message": "Graph did not produce a result"})


def list_documents() -> list[dict]:
    from app.storage.vector_store import vector_store
    return vector_store.list_documents()


def delete_document(doc_id: str) -> bool:
    from app.storage.vector_store import vector_store
    return vector_store.delete_by_doc_id(doc_id)


def get_supported_extensions() -> list[str]:
    exts = set()
    exts.update(TextProcessor.SUPPORTED_EXTENSIONS)
    exts.update(OCRProcessor.SUPPORTED_EXTENSIONS)
    exts.update(AudioProcessor.SUPPORTED_EXTENSIONS)
    return sorted(exts)
