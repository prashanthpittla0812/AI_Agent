from langchain_core.documents import Document


class TestVectorStoreManager:
    def test_compute_file_hash(self, sample_text_file):
        from app.storage.vector_store import vector_store
        h = vector_store.compute_file_hash(sample_text_file)
        assert isinstance(h, str)
        assert len(h) == 32

    def test_compute_file_hash_consistency(self, sample_text_file):
        from app.storage.vector_store import vector_store
        h1 = vector_store.compute_file_hash(sample_text_file)
        h2 = vector_store.compute_file_hash(sample_text_file)
        assert h1 == h2

    def test_document_exists_new(self, chroma_dir_override, fake_embeddings):
        from app.storage.vector_store import vector_store
        vs = vector_store
        vs.set_embeddings(fake_embeddings)
        assert vs.document_exists("nonexistenthash") is False

    def test_add_and_list_documents(self, chroma_dir_override, fake_embeddings):
        from app.storage.vector_store import vector_store
        vs = vector_store
        vs.set_embeddings(fake_embeddings)

        docs = [
            Document(
                page_content="Test content",
                metadata={
                    "doc_id": "test-1",
                    "filename": "test.txt",
                    "file_hash": "abc123",
                    "file_type": "text",
                    "chunk_index": 0,
                    "chunks": 1,
                    "timestamp": "2024-01-01T00:00:00",
                },
            )
        ]
        ids = vs.add_documents(docs)
        assert len(ids) == 1

        listed = vs.list_documents()
        assert len(listed) == 1
        assert listed[0]["filename"] == "test.txt"

    def test_delete_document(self, chroma_dir_override, fake_embeddings):
        from app.storage.vector_store import vector_store
        vs = vector_store
        vs.set_embeddings(fake_embeddings)

        doc_id = "delete-test"
        docs = [
            Document(
                page_content="Delete me",
                metadata={
                    "doc_id": doc_id,
                    "filename": "delete.txt",
                    "file_hash": "def456",
                    "file_type": "text",
                    "chunk_index": 0,
                    "chunks": 1,
                    "timestamp": "2024-01-01T00:00:00",
                },
            )
        ]
        vs.add_documents(docs)
        assert vs.delete_by_doc_id(doc_id) is True
        assert vs.delete_by_doc_id("nonexistent") is False

    def test_clear_collection(self, chroma_dir_override, fake_embeddings):
        from app.storage.vector_store import vector_store
        vs = vector_store
        vs.set_embeddings(fake_embeddings)

        doc_id = "clear-test"
        docs = [
            Document(
                page_content="Clear me",
                metadata={
                    "doc_id": doc_id,
                    "filename": "clear.txt",
                    "file_hash": "ghi789",
                    "file_type": "text",
                    "chunk_index": 0,
                    "chunks": 1,
                    "timestamp": "2024-01-01T00:00:00",
                },
            )
        ]
        vs.add_documents(docs)
        vs.clear()
        assert len(vs.list_documents()) == 0

    def test_document_exists_found(self, chroma_dir_override, fake_embeddings):
        from app.storage.vector_store import vector_store
        vs = vector_store
        vs.set_embeddings(fake_embeddings)

        docs = [
            Document(
                page_content="Exists test",
                metadata={
                    "doc_id": "exists-test",
                    "filename": "exists.txt",
                    "file_hash": "hash123",
                    "file_type": "text",
                    "chunk_index": 0,
                    "chunks": 1,
                    "timestamp": "2024-01-01T00:00:00",
                },
            )
        ]
        vs.add_documents(docs)
        assert vs.document_exists("hash123") is True
        assert vs.document_exists("nonexistent") is False
