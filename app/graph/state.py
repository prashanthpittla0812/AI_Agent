from typing import Optional, TypedDict

from langchain_core.documents import Document


class IngestionState(TypedDict):
    file_path: str
    original_filename: str
    file_hash: str
    processor_type: str
    extracted_text: str
    chunks: list[str]
    documents: list[Document]
    result: dict
    error: Optional[str]
    skipped: bool


class QueryState(TypedDict):
    question: str
    retrieved_docs: list[Document]
    context: str
    answer: str
    sources: list[dict]
