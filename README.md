# Enterprise AI Knowledge & Support Platform

## 1. Project Overview

An internal document assistant that lets users upload PDF and DOCX files, ask questions about their contents, and review the passages used to answer.

## 2. Problem Statement

Finding reliable answers in internal documents can take time. This application indexes uploaded documents and uses retrieval-augmented generation (RAG) to provide answers grounded in retrieved text. When no passages are retrieved, it reports that the documents do not contain sufficient information.

## 3. Key Features

- Upload multiple PDF or DOCX files, with file type and size validation.
- Extract text, retain PDF page references, split text into configurable chunks, and index it in FAISS.
- Detect duplicate files and delete documents with their indexed chunks.
- Ask questions in a simple chat interface and review source excerpts.
- Persist uploaded files and the vector index locally.
- Expose document, chat, health, source, and evaluation endpoints through FastAPI.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| API | FastAPI and Uvicorn |
| Interface | Streamlit |
| RAG and text splitting | LangChain |
| Vector search | FAISS CPU |
| Embeddings | OpenAI `text-embedding-3-small` |
| Chat model | OpenAI `gpt-4o-mini` |
| Document readers | PyPDF and python-docx |
| Configuration | python-dotenv and Pydantic Settings |

## 5. System Architecture

```mermaid
flowchart LR
    User --> UI[Streamlit interface]
    UI --> API[FastAPI]
    API --> Loader[PDF and DOCX extraction]
    Loader --> Splitter[Text splitting]
    Splitter --> Embeddings[OpenAI embeddings]
    Embeddings --> FAISS[(Local FAISS index)]
    API --> FAISS
    FAISS --> Context[Retrieved passages and sources]
    Context --> LLM[OpenAI GPT-4o-mini]
    LLM --> API
    API --> UI
```

## 6. Project Structure

```text
app/
  api/          FastAPI routes and request/response models
  embeddings/   OpenAI embedding setup
  evaluation/   Retrieval metric helpers
  ingestion/   PDF/DOCX loading and text splitting
  llm/          OpenAI chat provider and grounding prompt
  retrieval/    FAISS storage and retrieval
  config.py     Environment-based settings
  main.py       FastAPI application
frontend/
  streamlit_app.py
data/
  uploads/      Uploaded document files (runtime)
  vector_store/ FAISS index files (runtime)
tests/          Automated tests
.env.example    Environment variable template
requirements.txt
README.md
```

## 7. Installation and Setup

In PowerShell, open the project directory and create the virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks virtual environment activation, allow it for the current terminal with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.

## 8. Environment Configuration

Edit `.env` and set your own OpenAI API key:

```dotenv
OPENAI_API_KEY=your_api_key_here
```

Do not commit `.env` or share the key. Other supported settings are:

| Variable | Default | Description |
|---|---|---|
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat model |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model |
| `CHUNK_SIZE` | `800` | Chunk size in characters |
| `CHUNK_OVERLAP` | `150` | Overlap between chunks |
| `TOP_K` | `5` | Number of passages retrieved |
| `API_HOST` | `127.0.0.1` | Configured API host value |
| `API_PORT` | `8000` | Configured API port value |
| `MAX_UPLOAD_SIZE_MB` | `20` | Maximum size per uploaded file |

The documented run commands below set the API host and port directly through Uvicorn.

## 9. How to Run

With the virtual environment active, start the backend in one PowerShell window:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second PowerShell window from the project directory:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/streamlit_app.py
```

Open <http://localhost:8501> for the application. FastAPI's interactive API documentation is at <http://127.0.0.1:8000/docs>.

## 10. How to Use

1. Open the Streamlit application.
2. Select one or more PDF or DOCX files and choose **Upload documents**.
3. Wait for indexing to finish. The chat section appears when indexed documents are available.
4. Enter a question. Review the answer and expand **Sources** to see retrieved excerpts and page references when available.

## 11. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | API, OpenAI configuration flag, and index status |
| `POST` | `/documents/upload` | Upload files using the multipart `files` field |
| `GET` | `/documents` | List document records |
| `GET` | `/documents/{document_id}` | Retrieve one document record |
| `DELETE` | `/documents/{document_id}` | Delete a document and its indexed chunks |
| `POST` | `/chat` | Ask a question; accepts `question` and optional `history` |
| `GET` | `/sources` | List source document records |
| `GET` | `/evaluation` | Report whether evaluation data is available |

## 12. Evaluation

The evaluation module provides helpers to calculate Recall@K and Mean Reciprocal Rank from retrieved chunk IDs and labeled relevant chunk IDs. It also provides a retrieval timing helper. The `/evaluation` endpoint currently reports that labeled evaluation data and answer judgments have not been supplied; it does not report fabricated scores. Faithfulness and answer relevance are not currently measured by the application.

## 13. Limitations

- OpenAI API access and available quota are required for embedding and answer generation.
- Scanned PDFs are not OCR-processed.
- No authentication, tenant separation, or encryption-at-rest is implemented.
- The local FAISS docstore uses pickle-backed persistence; keep its application-managed directory private and do not load untrusted index files.
- The application has not been validated for production security or regulatory compliance.

## 14. Future Enhancements

- Add authentication and role-based document access.
- Add OCR support for scanned documents.
- Add a labeled evaluation dataset and report measured retrieval results.
- Add configurable relevance thresholds and optional reranking.
- Add coordinated storage for multi-worker or hosted deployments.
