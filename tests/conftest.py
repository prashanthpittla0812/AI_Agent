import pytest
import tempfile
from pathlib import Path

from langchain_core.embeddings import Embeddings


class FakeEmbeddings(Embeddings):
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[0.0] * 384 for _ in texts]

    def embed_query(self, text: str) -> list[float]:
        return [0.0] * 384


@pytest.fixture(autouse=True)
def test_settings(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-fake")
    monkeypatch.setenv("EMBEDDINGS_PROVIDER", "openai")


@pytest.fixture
def temp_dir():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        yield Path(d)


@pytest.fixture
def fake_embeddings():
    return FakeEmbeddings()


@pytest.fixture
def sample_text_file(temp_dir):
    path = temp_dir / "sample.txt"
    path.write_text("This is a sample text document for testing RAG ingestion.")
    return str(path)


@pytest.fixture
def sample_markdown_file(temp_dir):
    path = temp_dir / "readme.md"
    content = """# Test Document

This is a markdown document with some content.

## Section 1
Lorem ipsum dolor sit amet, consectetur adipiscing elit.

## Section 2
Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.
"""
    path.write_text(content)
    return str(path)


@pytest.fixture
def sample_image_file(temp_dir):
    from PIL import Image, ImageDraw
    path = temp_dir / "test_image.png"
    img = Image.new("RGB", (400, 100), color="white")
    draw = ImageDraw.Draw(img)
    draw.text((20, 40), "Hello OCR World", fill="black")
    img.save(path)
    return str(path)


@pytest.fixture
def chroma_dir_override(temp_dir, monkeypatch):
    db_dir = temp_dir / "chroma_test"
    db_dir.mkdir()
    from app.config import settings
    monkeypatch.setattr(settings, "chroma_db_dir", str(db_dir))
    return db_dir
