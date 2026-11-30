# Enterprise AI Knowledge & Support Platform

A local-first document assistant: upload PDF or DOCX files, index their text in a persistent FAISS store, and ask questions answered by OpenAI GPT-4o-mini with retrieved passages and source references. The application does not claim compliance certification or production security review.

## Features

- PDF page-aware and DOCX extraction; configurable chunking with source metadata.
- Duplicate detection by SHA-256, upload size/type validation, generated document IDs, and document deletion.
- OpenAI `text-embedding-3-small` embeddings and `gpt-4o-mini` grounded answers.
- FastAPI REST API and Streamlit dashboard for document management, chat, and evaluation status.
- No-context answers explicitly say when the index has no matching passage. Chat does not invent evaluation results.

## Architecture

```mermaid
flowchart LR
  U[User] --> S[Streamlit]
  S --> A[FastAPI]
  A --> I[PDF/DOCX extraction and chunking]
  I --> E[OpenAI embeddings]
  E --> F[(Persistent FAISS index)]
  A --> F
  F --> C[Retrieved context and citations]
  C --> L[OpenAI GPT-4o-mini]
  L --> A --> S
```

## Stack

Python 3.10+, FastAPI/Uvicorn for a documented API, Streamlit for the UI, LangChain document abstractions and text splitting, FAISS CPU for local vector search, PyPDF/python-docx for extraction, and OpenAI models for embedding and generation. OpenAI is required for indexing and answer generation; Ollama is not used.

## Prerequisites and Windows setup

Install Python 3.10 or newer and Git. In PowerShell, from the cloned repository:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```


## Run the application

In the first activated PowerShell terminal:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

In a second activated terminal:

```powershell
streamlit run frontend/streamlit_app.py
```

Open `http://localhost:8501`; API docs are at `http://127.0.0.1:8000/docs`. Upload PDF or DOCX files in Documents, then ask questions in Knowledge Assistant. The first successful upload creates `data/vector_store/index`; local uploaded originals and document metadata are stored under `data/` and excluded from Git.

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Backend, key-configured flag, index presence |
| POST | `/documents/upload` | Multipart list of `files` (PDF/DOCX; max configured MB each) |
| GET | `/documents` | List indexed document records |
| GET | `/documents/{document_id}` | Get one record |
| DELETE | `/documents/{document_id}` | Remove source and indexed chunks |
| POST | `/chat` | JSON `{ "question": "...", "history": [] }` |
| GET | `/sources` | Document catalog |
| GET | `/evaluation` | Current evaluation availability (no fabricated scores) |

Chat results include an answer, source filename/page, excerpts, and retrieval latency. Interactive OpenAPI docs are available at `/docs`.

## Evaluation

`app.evaluation.evaluator.retrieval_metrics` computes Recall@K and reciprocal rank for a supplied set of expected relevant chunk IDs. Retrieval latency is measured for each chat response. Faithfulness and answer relevance need annotated judgments or a separate evaluator call; no evaluator API call is enabled, and no scores are reported without data. To use retrieval metrics, build a labeled test set of queries and expected chunk IDs, run retrieval, then aggregate the returned metric values.

## Tests

```powershell
pytest -q
```

Tests mock API-dependent work where appropriate and do not require paid OpenAI calls. A live upload and chat require a valid key and available OpenAI API quota.

## Limitations and next steps

- Local single-process catalog/index; concurrent writes across multiple API workers are not coordinated.
- FAISS similarity scores are distances, and no calibrated relevance threshold is applied.
- LangChain FAISS persistence uses a pickle-backed docstore, so the application enables deserialization only for its local app-managed index directory. Keep that directory private and do not replace its files with untrusted artifacts.
- Scanned PDFs need OCR, which is not included.
- No authentication, tenant isolation, role-based access, or encryption-at-rest layer is included. Deploy only after a security review and appropriate controls.
- Add a versioned labeled evaluation corpus, optional reranking, auth, and managed storage before broader deployment.

## Future Improvement

**Hybrid Search and Reranking**

One improvement I would make is to introduce hybrid search by combining semantic vector search with keyword-based search.

I would also integrate a reranking model to select the most relevant document chunks before sending them to the LLM.

**Why?**

Semantic search alone may sometimes miss exact technical terms, keywords or document identifiers. Combining both search methods and reranking can improve retrieval accuracy, reduce irrelevant context and generate more reliable, context-grounded responses.

This is a proposed future enhancement and is not currently implemented.