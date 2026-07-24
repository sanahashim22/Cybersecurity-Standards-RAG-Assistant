
import hashlib
import ollama
from config import TOP_K
from document_loader import load_documents
from text_splitter import split_text
from embeddings import embed_text, embed_batch
from vector_store import VectorStore


class RAGEngine:
    def __init__(self):
        self.store = VectorStore()
        self.loaded_documents = [] 
    def build_knowledge_base(self, progress_callback=None):
        self.store.reset()
        docs = load_documents()
        self.loaded_documents = [d["filename"] for d in docs]
        total_chunks = 0
        for doc in docs:
            chunks = split_text(doc["text"])
            if not chunks:
                continue
            chunk_embeddings = embed_batch(chunks)
            ids = [
                hashlib.md5(f"{doc['filename']}-{i}".encode()).hexdigest()
                for i in range(len(chunks))
            ]
            metadatas = [
                {"source": doc["filename"], "chunk_index": i}
                for i in range(len(chunks))
            ]

            self.store.add_chunks(
                ids=ids,
                embeddings=chunk_embeddings,
                documents=chunks,
                metadatas=metadatas,
            )

            total_chunks += len(chunks)
            if progress_callback:
                progress_callback(doc["filename"], len(chunks))

        return {"documents": self.loaded_documents, "total_chunks": total_chunks}
    def retrieve(self, question, top_k=TOP_K):
        query_embedding = embed_text(question)
        results = self.store.query(query_embedding, top_k)
        chunks = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        retrieved = []
        for chunk, meta, dist in zip(chunks, metadatas, distances):
            retrieved.append({
                "text": chunk,
                "source": meta.get("source", "unknown"),
                "score": 1 - dist,  
            })
        return retrieved
    def answer(self, question, model, history=None, top_k=TOP_K):
        if self.store.count() == 0:
            return {
                "answer": (
                    "No documents are indexed yet. Add files to the docs/ "
                    "folder and click 'Restart & Reload Documents'."
                ),
                "sources": [],
                "retrieved_chunks": [],
            }
        retrieved = self.retrieve(question, top_k=top_k)
        if not retrieved:
            return {
                "answer": (
                    "I couldn't find any relevant information in the "
                    "loaded documents to answer that question."
                ),
                "sources": [],
                "retrieved_chunks": [],
            }
        context_block = "\n\n---\n\n".join(
            f"[Source: {r['source']}]\n{r['text']}" for r in retrieved
        )
        system_prompt = (
            "You are a cybersecurity standards assistant. Answer the "
            "user's question using ONLY the context provided below, which "
            "was retrieved from official cybersecurity standard documents "
            "supplied by the user. If the answer is not present in the "
            "context, clearly say the documents do not contain enough "
            "information to answer - do not guess or use outside "
            "knowledge. Cite the source document name(s) you used when "
            "relevant.\n\n"
            f"CONTEXT:\n{context_block}"
        )
        messages = [{"role": "system", "content": system_prompt}]
        if history:
            for past_q, past_a in history[-3:]:
                messages.append({"role": "user", "content": past_q})
                messages.append({"role": "assistant", "content": past_a})
        messages.append({"role": "user", "content": question})
        response = ollama.chat(model=model, messages=messages)
        answer_text = response["message"]["content"]
        sources = sorted(set(r["source"] for r in retrieved))
        return {
            "answer": answer_text,
            "sources": sources,
            "retrieved_chunks": retrieved,
        }
