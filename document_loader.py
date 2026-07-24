
import os
from pypdf import PdfReader
from config import DOCS_DIR

def load_documents():
    docs = []
    if not os.path.isdir(DOCS_DIR):
        os.makedirs(DOCS_DIR, exist_ok=True)
        return docs
    for filename in sorted(os.listdir(DOCS_DIR)):
        filepath = os.path.join(DOCS_DIR, filename)
        if not os.path.isfile(filepath):
            continue
        ext = filename.lower().rsplit(".", 1)[-1]
        try:
            if ext == "pdf":
                text = _read_pdf(filepath)
            elif ext == "txt":
                text = _read_txt(filepath)
            else:
                continue
        except Exception as exc:
            print(f"[document_loader] Failed to read '{filename}': {exc}")
            continue
        if text and text.strip():
            docs.append({"filename": filename, "text": text})
        else:
            print(f"[document_loader] '{filename}' produced no extractable text.")
    return docs
def _read_pdf(filepath):
    reader = PdfReader(filepath)
    pages_text = []
    for page in reader.pages:
        pages_text.append(page.extract_text() or "")
    return "\n".join(pages_text)
def _read_txt(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()
def list_document_names():
    if not os.path.isdir(DOCS_DIR):
        return []
    return sorted(
        f for f in os.listdir(DOCS_DIR)
        if f.lower().endswith((".pdf", ".txt"))
    )
