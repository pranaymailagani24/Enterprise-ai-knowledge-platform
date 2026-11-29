from app.config import get_settings

def create_embeddings():
    settings = get_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Add it to .env to use AI features.")
    try:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(model=settings.openai_embedding_model, api_key=settings.openai_api_key, max_retries=3, request_timeout=30)
    except ImportError as exc:
        raise RuntimeError("Install langchain-openai to enable embeddings.") from exc
