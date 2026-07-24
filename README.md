# 🛡️ Cybersecurity Standards RAG Assistant

A fully **offline** Retrieval-Augmented Generation (RAG) application that lets you ask natural-language questions about cybersecurity standards, **NIST CSF 2.0, ISO/IEC 27001, NIST SP 800-53, CIS Controls, OWASP**, and more — using locally hosted LLMs served by [Ollama](https://ollama.com). No cloud APIs, no data leaving your machine.

> Ask "What does ISO 27001 require for access control?" and get an answer grounded strictly in the documents you provide, not the model's general knowledge.

---

## ✨ Features

- 📄 **Multi-format ingestion** — drop `.pdf` or `.txt` cybersecurity standards into `docs/`, no code changes needed
- 🔍 **True semantic search** — embeddings + cosine similarity via ChromaDB, not keyword matching
- 🤖 **100% local inference** — all embedding and chat generation runs through Ollama on your own machine
- 🔁 **Model selection** — switch between Llama 3.2, Qwen2.5, Gemma2, Phi-4 Mini, and more from a dropdown
- 💬 **Conversational follow-ups** — recent Q&A history is preserved for coherent multi-turn conversations
- 🧠 **Grounded answers only** — the assistant explicitly says when it can't find an answer in your documents, instead of guessing
- 🔄 **One-click reload** — add new documents anytime and rebuild the knowledge base instantly

---

## 🏗️ Architecture

```
docs/*.pdf, *.txt
       │
       ▼
document_loader.py   --  extracts raw text from each file
       │
       ▼
text_splitter.py     --  splits text into overlapping chunks
       │
       ▼
embeddings.py         --  embeds each chunk via nomic-embed-text (Ollama)
       │
       ▼
vector_store.py       ──  stores vectors in a local ChromaDB index
       │
       ▼  (at question time)
rag_engine.py          --  retrieves top-K similar chunks, builds a
       │                    context-only prompt, calls the selected LLM
       ▼
app.py (Streamlit UI)   --  question box, answer, sources, model picker,
                             document list, restart/reload button
```

| File | Responsibility |
|---|---|
| `config.py` | Central settings — paths, models, chunk size, top-K |
| `document_loader.py` | Reads `.pdf` / `.txt` files from `docs/` |
| `text_splitter.py` | Splits text into overlapping chunks |
| `embeddings.py` | Wraps Ollama's `nomic-embed-text` embedding calls |
| `vector_store.py` | Local persistent ChromaDB vector index |
| `rag_engine.py` | Orchestrates ingestion, retrieval, and answer generation |
| `app.py` | Streamlit user interface |
| `docs/` | Drop your cybersecurity standard documents here |

---

## 🧰 Tech Stack

- **[Streamlit](https://streamlit.io)** — web UI
- **[Ollama](https://ollama.com)** — runs local LLMs and the embedding model, no cloud calls
- **nomic-embed-text** — mandatory embedding model
- **Llama 3.2 / Qwen2.5 / Gemma2 / Phi-4 Mini** — selectable local chat models
- **[ChromaDB](https://www.trychroma.com)** — local, on-disk vector database
- **[pypdf](https://pypi.org/project/pypdf/)** — PDF text extraction

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/download) installed and running

### 1. Clone the repo
```bash
git clone https://github.com/<sanahashim22>/<Cybersecurity-Standards-RAG-Assistant>.git
cd <Cybersecurity-Standards-RAG-Assistant>
```

### 2. Pull the required Ollama models
```bash
ollama pull nomic-embed-text
ollama pull llama3.2
ollama pull qwen2.5:1.5b
ollama pull gemma2:2b
ollama pull phi4-mini
```
> `nomic-embed-text` is mandatory. Pull only the chat models you plan to use.

### 3. Set up the Python environment
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run app.py
```
Open the URL Streamlit prints (typically `http://localhost:8501`), then click **🔄 Restart & Reload Documents** in the sidebar to build the knowledge base from the sample documents included in `docs/`.

---

## 📥 Adding Your Own Documents

1. Download official standard documents (e.g. NIST CSF 2.0 and NIST SP 800-53 from [nist.gov](https://www.nist.gov/cyberframework), CIS Controls from [cisecurity.org](https://www.cisecurity.org/controls), OWASP Top 10 from [owasp.org](https://owasp.org/www-project-top-ten/)).
2. Copy the `.pdf` or `.txt` file(s) directly into the `docs/` folder.
3. Click **🔄 Restart & Reload Documents** in the running app.

No renaming, no code edits — new files are picked up automatically.

---

## 💡 Example Questions

- What are the functions of the NIST Cybersecurity Framework?
- Explain the Identify function.
- What does ISO 27001 require for access control?
- How is Incident Response handled?
- What are the requirements for Asset Management?

---

## ⚠️ Notes & Limitations

- Scanned/image-only PDFs won't extract text (no OCR built in).
- Answer quality depends on which chat model you select — smaller models (e.g. `qwen2.5:1.5b`) are faster but less nuanced than larger ones.
- Conversation memory covers the last 3 exchanges by default (configurable in `rag_engine.py`).

---

## 📄 License

This project is provided as-is for educational and demonstration purposes.
