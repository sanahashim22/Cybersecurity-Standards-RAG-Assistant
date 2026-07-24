
import os
DOCS_DIR = "docs"
VECTOR_DB_DIR = "vector_store"
COLLECTION_NAME = "cyber_standards"
EMBEDDING_MODEL = "nomic-embed-text"
SUPPORTED_LLMS = [
    "llama3.2",
    "qwen2.5:1.5b",
    "gemma2:2b",
    "phi4-mini",
    "gemma4:e2b",
]

CHUNK_SIZE = 800       #this is characters per chunk
CHUNK_OVERLAP = 150    #this is characters of overlap between consecutive chunks
TOP_K = 4
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
