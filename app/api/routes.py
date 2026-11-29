import hashlib, json, logging, time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from app.config import get_settings
from app.ingestion.document_loader import load_document
from app.ingestion.text_splitter import split_documents
from app.retrieval.vector_store import VectorStore
from app.llm.openai_provider import answer_question

log = logging.getLogger(__name__)
router = APIRouter()
store = VectorStore()
catalog_path = get_settings().data_dir / "documents.json"

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    history: list[dict] = Field(default_factory=list, max_length=20)
class ChatResponse(BaseModel):
    answer: str
    sources: list[dict]
    retrieval_latency_ms: float

def _catalog():
    try: return json.loads(catalog_path.read_text(encoding="utf-8")) if catalog_path.exists() else []
    except (OSError, json.JSONDecodeError): return []
def _save_catalog(items):
    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = catalog_path.with_suffix(".tmp"); tmp.write_text(json.dumps(items, indent=2), encoding="utf-8"); tmp.replace(catalog_path)

@router.get("/health")
def health():
    return {"status":"ok", "openai_configured":bool(get_settings().openai_api_key), "vector_store_exists":(get_settings().vector_dir / "index").exists()}

@router.post("/documents/upload")
async def upload_documents(files: list[UploadFile] = File(...)):
    settings = get_settings(); results=[]; catalog=_catalog()
    for file in files:
        name=Path(file.filename or "").name
        if Path(name).suffix.lower() not in {".pdf", ".docx"}:
            results.append({"filename":name,"status":"error","error":"Only PDF and DOCX files are supported."}); continue
        payload=await file.read()
        if len(payload) > settings.max_upload_size_mb * 1024 * 1024:
            results.append({"filename":name,"status":"error","error":f"File exceeds {settings.max_upload_size_mb} MB limit."}); continue
        digest=hashlib.sha256(payload).hexdigest()
        if any(d.get("sha256")==digest for d in catalog):
            results.append({"filename":name,"status":"duplicate","error":"This file has already been uploaded."}); continue
        doc_id=str(uuid4())
        try:
            pages=load_document(__import__("io").BytesIO(payload), name)
            for page in pages: page.metadata.update(document_id=doc_id, sha256=digest)
            chunks=split_documents(pages, settings.chunk_size, settings.chunk_overlap)
            # Persist privately with generated IDs; never trust client paths.
            settings.uploads_dir.mkdir(parents=True, exist_ok=True)
            saved=settings.uploads_dir / f"{doc_id}{Path(name).suffix.lower()}"; saved.write_bytes(payload)
            store.add_documents(chunks)
            record={"document_id":doc_id,"filename":name,"sha256":digest,"uploaded_at":datetime.now(timezone.utc).isoformat(),"chunks":len(chunks)}
            catalog.append(record); _save_catalog(catalog)
            results.append({**record,"status":"indexed"})
        except Exception as exc:
            log.exception("Document ingestion failed for %s", name)
            results.append({"filename":name,"status":"error","error":str(exc)})
    return {"results":results}

@router.get("/documents")
def list_documents(): return _catalog()

@router.get("/documents/{document_id}")
def get_document(document_id: str):
    item=next((d for d in _catalog() if d["document_id"]==document_id),None)
    if not item: raise HTTPException(404,"Document not found.")
    return item

@router.delete("/documents/{document_id}")
def delete_document(document_id: str):
    items=_catalog(); item=next((d for d in items if d["document_id"]==document_id),None)
    if not item: raise HTTPException(404,"Document not found.")
    store.delete_document(document_id)
    path=get_settings().uploads_dir / f"{document_id}{Path(item['filename']).suffix.lower()}"
    path.unlink(missing_ok=True); _save_catalog([d for d in items if d["document_id"]!=document_id])
    return {"deleted":document_id}

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    start=time.perf_counter()
    try: hits=store.search(request.question, get_settings().top_k)
    except Exception as exc:
        log.exception("Retrieval failed")
        message = str(exc) if isinstance(exc, RuntimeError) else "Retrieval service failed. Check OpenAI configuration and connectivity."
        raise HTTPException(503,message) from exc
    elapsed=(time.perf_counter()-start)*1000
    if not hits: return ChatResponse(answer="The uploaded documents do not contain sufficient information to answer this question.",sources=[],retrieval_latency_ms=elapsed)
    sources=[]; context_parts=[]
    for doc,score in hits:
        label=f"{doc.metadata.get('source','Unknown')}" + (f", page {doc.metadata['page']}" if doc.metadata.get("page") else "")
        sources.append({"document":label,"document_id":doc.metadata.get("document_id"),"page":doc.metadata.get("page"),"excerpt":doc.page_content[:1200],"distance":float(score)})
        context_parts.append(f"[{label}]\n{doc.page_content}")
    try: answer=answer_question(request.question,"\n\n".join(context_parts),request.history)
    except Exception as exc:
        log.exception("Answer generation failed")
        message = str(exc) if isinstance(exc, RuntimeError) else "Answer generation service failed. Check OpenAI configuration and connectivity."
        raise HTTPException(503,message) from exc
    return ChatResponse(answer=answer,sources=sources,retrieval_latency_ms=elapsed)

@router.get("/sources")
def sources(): return [d for d in _catalog()]

@router.get("/evaluation")
def evaluation():
    return {"available":False,"metrics":{},"message":"No labeled evaluation dataset or answer judgments have been provided. Metrics are not fabricated."}
