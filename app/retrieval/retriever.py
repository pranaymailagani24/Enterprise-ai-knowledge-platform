from app.retrieval.vector_store import VectorStore

def retrieve(query: str, k: int = 5, store: VectorStore | None = None):
    return (store or VectorStore()).search(query, k=k)
