
import ollama
from config import EMBEDDING_MODEL
def embed_text(text):
    response = ollama.embeddings(model=EMBEDDING_MODEL, prompt=text)
    return response["embedding"]
def embed_batch(texts):
    return [embed_text(t) for t in texts]
