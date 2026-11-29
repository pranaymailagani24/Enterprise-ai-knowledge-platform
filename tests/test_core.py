from io import BytesIO
from docx import Document as DocxDocument
import pytest
from langchain_core.documents import Document
from app.ingestion.document_loader import load_document
from app.ingestion.text_splitter import split_documents
from app.evaluation.evaluator import retrieval_metrics

def test_docx_extracts_text_and_metadata():
    doc = DocxDocument(); doc.add_paragraph("Leave requests require manager approval."); buf = BytesIO(); doc.save(buf); buf.seek(0)
    loaded = load_document(buf, "policy.docx")
    assert "manager approval" in loaded[0].page_content
    assert loaded[0].metadata == {"source": "policy.docx", "page": None}

def test_invalid_and_empty_documents():
    with pytest.raises(ValueError, match="Only PDF"):
        load_document(BytesIO(b"hello"), "script.txt")
    doc = DocxDocument(); buf = BytesIO(); doc.save(buf); buf.seek(0)
    with pytest.raises(ValueError, match="no extractable text"):
        load_document(buf, "empty.docx")

def test_split_preserves_metadata():
    doc = Document(page_content="abc " * 100, metadata={"source": "policy.pdf", "page": 4, "document_id": "x"})
    chunks = split_documents([doc], chunk_size=80, chunk_overlap=10)
    assert len(chunks) > 1
    assert all(c.metadata["source"] == "policy.pdf" and c.metadata["page"] == 4 and c.metadata["document_id"] == "x" for c in chunks)

def test_bad_split_settings():
    with pytest.raises(ValueError): split_documents([], 10, 10)

def test_retrieval_metrics():
    assert retrieval_metrics(["a", "x", "b"], {"b"}, 3) == {"recall_at_k": 1.0, "mean_reciprocal_rank": 1/3}
