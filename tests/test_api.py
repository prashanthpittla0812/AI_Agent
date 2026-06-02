import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app
from app.config import settings
from app.storage.vector_store import vector_store


from langchain_core.messages import AIMessage


def fake_llm(messages):
    return AIMessage(content="This is a test answer based on the provided context.")


@pytest.fixture(autouse=True)
def setup_fake_embeddings(fake_embeddings):
    vector_store.set_embeddings(fake_embeddings)
    yield
    vector_store.set_embeddings(None)
    vector_store.clear()


@pytest.fixture(autouse=True)
def mock_llm():
    with patch("app.graph.query_graph.get_llm", return_value=fake_llm):
        yield


client = TestClient(app)


class TestAPIHealth:
    def test_health_endpoint(self):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["app"] == settings.app_name


class TestAPIDocuments:
    def test_list_documents_empty(self):
        response = client.get("/api/documents")
        assert response.status_code == 200
        data = response.json()
        assert "documents" in data

    def test_upload_text_file(self, sample_text_file):
        with open(sample_text_file, "rb") as f:
            response = client.post(
                "/api/upload",
                files={"file": ("test.txt", f, "text/plain")},
            )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["filename"] == "test.txt"

    def test_upload_duplicate(self, sample_text_file):
        with open(sample_text_file, "rb") as f:
            client.post(
                "/api/upload",
                files={"file": ("dup.txt", f, "text/plain")},
            )
        with open(sample_text_file, "rb") as f:
            response = client.post(
                "/api/upload",
                files={"file": ("dup.txt", f, "text/plain")},
            )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "skipped"

    def test_upload_unsupported_type(self, temp_dir):
        path = temp_dir / "test.xyz"
        path.write_text("unsupported")
        with open(str(path), "rb") as f:
            response = client.post(
                "/api/upload",
                files={"file": ("test.xyz", f, "application/octet-stream")},
            )
        assert response.status_code == 400

    def test_upload_no_filename(self):
        response = client.post("/api/upload")
        assert response.status_code == 422

    def test_supported_extensions(self):
        response = client.get("/api/extensions")
        assert response.status_code == 200
        data = response.json()
        assert "extensions" in data
        assert ".txt" in data["extensions"]
        assert ".pdf" in data["extensions"]
        assert ".png" in data["extensions"]
        assert ".mp3" in data["extensions"]

    def test_list_documents_after_upload(self, sample_text_file):
        with open(sample_text_file, "rb") as f:
            client.post(
                "/api/upload",
                files={"file": ("test.txt", f, "text/plain")},
            )
        response = client.get("/api/documents")
        assert response.status_code == 200
        data = response.json()
        assert len(data["documents"]) == 1
        assert data["documents"][0]["filename"] == "test.txt"

    def test_delete_document(self, sample_text_file):
        with open(sample_text_file, "rb") as f:
            upload_resp = client.post(
                "/api/upload",
                files={"file": ("test.txt", f, "text/plain")},
            )
        doc_id = upload_resp.json()["doc_id"]
        response = client.delete(f"/api/documents/{doc_id}")
        assert response.status_code == 200
        assert response.json()["status"] == "deleted"

        response = client.delete(f"/api/documents/{doc_id}")
        assert response.status_code == 404

    def test_query_without_documents(self):
        response = client.post("/api/query", json={"question": "test"})
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "sources" in data

    def test_query_empty_question(self):
        response = client.post("/api/query", json={"question": ""})
        assert response.status_code == 400

    def test_query_valid(self, sample_text_file):
        with open(sample_text_file, "rb") as f:
            client.post(
                "/api/upload",
                files={"file": ("test.txt", f, "text/plain")},
            )
        response = client.post("/api/query", json={"question": "What is in the document?"})
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert isinstance(data["sources"], list)


class TestAPIClear:
    def test_clear_endpoint(self):
        response = client.post("/api/clear")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "cleared"
