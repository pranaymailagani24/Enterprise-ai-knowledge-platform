from pathlib import Path
import shutil
from uuid import uuid4
from langchain_core.embeddings import Embeddings
from langchain_core.documents import Document
from app.retrieval.vector_store import VectorStore

class TinyEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [[float(text.lower().count("policy")), float(text.lower().count("holiday")), 1.0] for text in texts]

    def embed_query(self, text):
        return [float(text.lower().count("policy")), float(text.lower().count("holiday")), 1.0]

def test_faiss_persist_search_and_delete():
    path = Path(__file__).parent / f"faiss-test-{uuid4().hex}"
    try:
        store = VectorStore(path, TinyEmbeddings())
        store.add_documents([
            Document(page_content="Policy details", metadata={"document_id": "one", "source": "policy.docx"}),
            Document(page_content="Holiday calendar", metadata={"document_id": "two", "source": "holidays.pdf", "page": 2}),
        ])
        reopened = VectorStore(path, TinyEmbeddings())
        hits = reopened.search("policy", k=1)
        assert hits[0][0].metadata["source"] == "policy.docx"
        reopened.delete_document("one")
        assert all(doc.metadata["document_id"] != "one" for doc, _ in reopened.search("policy", k=5))
    finally:
        shutil.rmtree(path, ignore_errors=True)
