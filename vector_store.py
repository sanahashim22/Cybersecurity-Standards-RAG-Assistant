

import os
import chromadb
from config import VECTOR_DB_DIR, COLLECTION_NAME
class VectorStore:
    def __init__(self):
        os.makedirs(VECTOR_DB_DIR, exist_ok=True)
        self.client = chromadb.PersistentClient(path=VECTOR_DB_DIR)
        self.collection = None
        self._init_collection()

    def _init_collection(self):
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def reset(self):
        try:
            self.client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
        self._init_collection()
    def add_chunks(self, ids, embeddings, documents, metadatas):
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )
    def query(self, query_embedding, top_k):
        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )
    def count(self):
        return self.collection.count()
