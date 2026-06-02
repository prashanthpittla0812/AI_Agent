from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "AI Knowledge Assistant"
    debug: bool = False
    upload_dir: str = "uploads"
    chroma_db_dir: str = "chroma_db"

    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:1b"
    ollama_keep_alive: str = "10m"
    answer_max_tokens: int = 512
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: Optional[str] = None
    anthropic_model: str = "claude-3-haiku-20240307"

    embeddings_provider: str = "ollama"
    ollama_embedding_model: str = "nomic-embed-text"
    embedding_model: str = "nomic-embed-text"

    ocr_provider: str = "pytesseract"
    ocr_languages: str = "eng"

    asr_provider: str = "faster_whisper"
    whisper_model_size: str = "base"
    openai_audio_model: str = "whisper-1"

    chunk_size: int = 1000
    chunk_overlap: int = 200

    retrieval_k: int = 4
    reset_vector_store_on_embedding_mismatch: bool = True

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value):
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "production", "prod"}:
                return False
            if normalized in {"debug", "development", "dev"}:
                return True
        return value


settings = Settings()
