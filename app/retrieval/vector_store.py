"""Persistent FAISS index. LangChain's FAISS loader uses pickle; loading is enabled only
for the private, application-managed directory created by this service."""
from pathlib import Path
from langchain_core.documents import Document
from app.config import get_settings

class VectorStore:
    def __init__(self, directory: Path | None = None, embeddings=None):
        self.directory = Path(directory or get_settings().vector_dir)
        self.embeddings = embeddings
        self.index = None

    def _embedder(self):
        if self.embeddings is None:
            from app.embeddings.embedding_service import create_embeddings
            self.embeddings = create_embeddings()
        return self.embeddings

    def load(self):
        path = self.directory / "index"
        if path.exists():
            from langchain_community.vectorstores import FAISS
            self.index = FAISS.load_local(str(path), self._embedder(), allow_dangerous_deserialization=True)
        return self.index

    def add_documents(self, documents: list[Document]):
        if not documents: return
        from langchain_community.vectorstores import FAISS
        embedder = self._embedder()
        self.index = self.index or self.load()
        if self.index is None: self.index = FAISS.from_documents(documents, embedder)
        else: self.index.add_documents(documents)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.index.save_local(str(self.directory / "index"))

    def search(self, query: str, k: int = 5):
        index = self.index or self.load()
        return [] if index is None else index.similarity_search_with_score(query, k=k)

    def delete_document(self, document_id: str):
        index = self.index or self.load()
        if index is None: return
        ids = [key for key, doc in index.docstore._dict.items() if doc.metadata.get("document_id") == document_id]
        if ids:
            index.delete(ids)
            index.save_local(str(self.directory / "index"))
