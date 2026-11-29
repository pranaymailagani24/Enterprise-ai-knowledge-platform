"""Safe extraction of supported office documents."""
from pathlib import Path
from io import BytesIO
from typing import BinaryIO
from docx import Document as DocxDocument
from pypdf import PdfReader
from langchain_core.documents import Document

SUPPORTED_EXTENSIONS = {".pdf", ".docx"}

def load_document(source: str | Path | BinaryIO, filename: str | None = None) -> list[Document]:
    if isinstance(source, (str, Path)):
        path = Path(source)
        filename = filename or path.name
        payload = path.read_bytes()
    else:
        filename = filename or getattr(source, "name", "document")
        payload = source.read()
    name = Path(filename).name
    suffix = Path(name).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError("Only PDF and DOCX files are supported.")
    pages: list[Document] = []
    try:
        if suffix == ".pdf":
            reader = PdfReader(BytesIO(payload))
            for i, page in enumerate(reader.pages, 1):
                text = (page.extract_text() or "").strip()
                if text:
                    pages.append(Document(page_content=text, metadata={"source": name, "page": i}))
        else:
            doc = DocxDocument(BytesIO(payload))
            text = "\n".join(p.text for p in doc.paragraphs if p.text.strip()).strip()
            if text:
                pages.append(Document(page_content=text, metadata={"source": name, "page": None}))
    except Exception as exc:
        raise ValueError(f"Could not read {name}: the file may be damaged or invalid.") from exc
    if not pages:
        raise ValueError(f"{name} contains no extractable text.")
    return pages
