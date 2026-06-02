import hashlib
from pathlib import Path
from typing import Optional

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import VectorStoreRetriever

from app.config import settings
from app.core.llm_utils import get_embeddings


def _is_embedding_dimension_error(exc: Exception) -> bool:
    message = str(exc).lower()
    return "expecting embedding with dimension" in message and "got" in message


def _is_collection_missing_error(exc: Exception) -> bool:
    message = str(exc).lower()
    return "collection" in message and "does not exist" in message


def _is_recoverable_collection_error(exc: Exception) -> bool:
    return _is_embedding_dimension_error(exc) or _is_collection_missing_error(exc)


class VectorStoreManager:
    def __init__(self):
        self._db: Optional[Chroma] = None
        self._embedding_fn: Optional[Embeddings] = None

    def set_embeddings(self, embedding_fn: Embeddings) -> None:
        self._embedding_fn = embedding_fn
        self._db = None

    def _get_embeddings(self) -> Embeddings:
        if self._embedding_fn is None:
            self._embedding_fn = get_embeddings()
        return self._embedding_fn

    def get_collection(self) -> Chroma:
        if self._db is None:
            self._db = self._create_collection()
        return self._db

    def _create_collection(self) -> Chroma:
        persist_dir = Path(settings.chroma_db_dir)
        persist_dir.mkdir(parents=True, exist_ok=True)
        return Chroma(
            collection_name="documents",
            embedding_function=self._get_embeddings(),
            persist_directory=str(persist_dir),
        )

    def _reset_collection(self) -> None:
        self._db = None
        try:
            db = self._create_collection()
            db.delete_collection()
        except Exception:
            pass
        self._db = None

    def _should_recover(self, exc: Exception) -> bool:
        return (
            settings.reset_vector_store_on_embedding_mismatch
            and _is_recoverable_collection_error(exc)
        )

    def _get_existing(self, **kwargs) -> dict:
        db = self.get_collection()
        try:
            return db.get(**kwargs)
        except Exception as exc:
            if not self._should_recover(exc):
                raise
            self._reset_collection()
            persist_dir = Path(settings.chroma_db_dir)
            persist_dir.mkdir(parents=True, exist_ok=True)
            db = Chroma(
                collection_name="documents",
                embedding_function=self._get_embeddings(),
                persist_directory=str(persist_dir),
            )
            return db.get(**kwargs)

    def add_documents(self, documents: list[Document]) -> list[str]:
        db = self.get_collection()
        try:
            return db.add_documents(documents)
        except Exception as exc:
            if not self._should_recover(exc):
                raise
            self._reset_collection()
            db = self.get_collection()
            return db.add_documents(documents)

    def get_retriever(self) -> VectorStoreRetriever:
        db = self.get_collection()
        return db.as_retriever(search_kwargs={"k": settings.retrieval_k})

    def similarity_search(self, query: str, k: Optional[int] = None) -> list[Document]:
        db = self.get_collection()
        try:
            return db.similarity_search(query, k=k or settings.retrieval_k)
        except Exception as exc:
            if not self._should_recover(exc):
                raise
            self._reset_collection()
            return []

    def delete_document(self, doc_id: str) -> None:
        db = self.get_collection()
        db.delete(ids=[doc_id])

    def list_documents(self) -> list[dict]:
        all_docs = self._get_existing(include=["metadatas"])
        seen = {}
        for i, doc_id in enumerate(all_docs["ids"]):
            meta = all_docs["metadatas"][i] if all_docs["metadatas"] else {}
            key = meta.get("doc_id", doc_id)
            if key not in seen:
                seen[key] = {
                    "id": key,
                    "filename": meta.get("filename", "unknown"),
                    "file_type": meta.get("file_type", "unknown"),
                    "chunks": meta.get("chunks", 1),
                    "timestamp": meta.get("timestamp", ""),
                }
        return list(seen.values())

    def document_exists(self, file_hash: str) -> bool:
        existing = self._get_existing(where={"file_hash": file_hash})
        return len(existing["ids"]) > 0

    def get_document_by_hash(self, file_hash: str) -> Optional[dict]:
        existing = self._get_existing(where={"file_hash": file_hash}, include=["metadatas"])
        if not existing["ids"]:
            return None
        meta = existing["metadatas"][0] if existing["metadatas"] else {}
        return {
            "id": meta.get("doc_id", existing["ids"][0]),
            "filename": meta.get("filename", "unknown"),
            "file_type": meta.get("file_type", "unknown"),
            "chunks": meta.get("chunks", 1),
            "timestamp": meta.get("timestamp", ""),
        }

    def delete_by_doc_id(self, doc_id: str) -> bool:
        db = self.get_collection()
        ids = self._get_existing(where={"doc_id": doc_id})["ids"]
        if not ids:
            return False
        db.delete(ids=ids)
        return True

    def clear(self) -> None:
        try:
            db = self.get_collection()
            db.delete_collection()
        except Exception:
            pass
        self._db = None

    @property
    def embedding_function(self) -> Embeddings:
        return self._get_embeddings()

    @staticmethod
    def compute_file_hash(file_path: str) -> str:
        hasher = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hasher.update(chunk)
        return hasher.hexdigest()


vector_store = VectorStoreManager()
