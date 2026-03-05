import pytest
from unittest.mock import patch


def test_chunk_text():
    from app.services.chroma_service import chunk_text
    chunks = chunk_text("word " * 1000, chunk_size=100, overlap=10)
    assert len(chunks) > 1
    assert all(len(c.split()) <= 100 for c in chunks)


def test_ingest_and_retrieve(tmp_path):
    doc = tmp_path / "test_doc.txt"
    doc.write_text("Customer churn is critical. High ticket volume increases churn risk significantly.")

    with patch("app.services.chroma_service.settings") as ms:
        ms.CHROMA_PERSIST_DIR = str(tmp_path / "chroma")
        ms.CHROMA_COLLECTION = "test_col"
        ms.TOP_K = 2
        import importlib
        import app.services.chroma_service as cs
        importlib.reload(cs)
        count = cs.ingest_documents(str(tmp_path))
        assert count > 0
        results = cs.retrieve("churn risk", top_k=2)
        assert isinstance(results, list)


def test_retrieve_returns_metadata_fields(tmp_path):
    doc = tmp_path / "meta.txt"
    doc.write_text("This document discusses billing disputes and escalation procedures.")

    with patch("app.services.chroma_service.settings") as ms:
        ms.CHROMA_PERSIST_DIR = str(tmp_path / "chroma2")
        ms.CHROMA_COLLECTION = "test_meta"
        ms.TOP_K = 1
        import importlib
        import app.services.chroma_service as cs
        importlib.reload(cs)
        cs.ingest_documents(str(tmp_path))
        results = cs.retrieve("billing", top_k=1)
        if results:
            r = results[0]
            assert "source" in r
            assert "doc_link" in r
            assert "doc_id" in r
            assert "quote" in r
