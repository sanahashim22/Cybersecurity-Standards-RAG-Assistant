
import streamlit as st
from config import SUPPORTED_LLMS, TOP_K
from document_loader import list_document_names
from rag_engine import RAGEngine
st.set_page_config(page_title="Cybersecurity Standards RAG", layout="wide")


@st.cache_resource
def get_engine():
    return RAGEngine()


engine = get_engine()
if "kb_built" not in st.session_state:
    st.session_state.kb_built = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [] 
if "loaded_docs" not in st.session_state:
    st.session_state.loaded_docs = []
    
with st.sidebar:
    st.header("⚙️ Settings")

    selected_model = st.selectbox(
        "LLM Model (served locally via Ollama)",
        SUPPORTED_LLMS,
        index=0,
        help="Make sure you've run `ollama pull <model>` for this model first.",
    )

    top_k = st.slider(
        "Chunks to retrieve (Top-K)", min_value=2, max_value=10, value=TOP_K
    )

    st.divider()
    st.subheader("📄 Documents in docs/")
    doc_names = list_document_names()
    if doc_names:
        for name in doc_names:
            st.write(f"• {name}")
    else:
        st.info("No documents found. Add .pdf or .txt files to the docs/ folder.")
    st.divider()
    if st.button("🔄 Restart & Reload Documents", use_container_width=True):
        progress_area = st.empty()
        with st.spinner("Rebuilding knowledge base... first run can take a while."):
            def progress_callback(filename, n_chunks):
                progress_area.write(f"Embedded **{filename}** → {n_chunks} chunks")
            result = engine.build_knowledge_base(progress_callback=progress_callback)

        st.session_state.kb_built = True
        st.session_state.loaded_docs = result["documents"]
        st.session_state.chat_history = []
        st.success(
            f"Knowledge base rebuilt: {len(result['documents'])} document(s), "
            f"{result['total_chunks']} chunk(s) indexed."
        )
    st.divider()
    st.caption("Runs fully offline via Ollama. No cloud LLM APIs are used.")
st.title("🛡️ Cybersecurity Standards RAG Assistant")
st.caption(
    "Ask questions about NIST CSF, ISO 27001, NIST SP 800-53, CIS Controls, "
    "OWASP, or any other cybersecurity standard placed in the docs/ folder."
)

if not st.session_state.kb_built:
    st.warning(
        "No knowledge base built yet. Click **Restart & Reload Documents** "
        "in the sidebar to ingest files from the docs/ folder."
    )
st.subheader(f"Current model: `{selected_model}`")
question = st.text_input(
    "Ask a question about the loaded cybersecurity standards:",
    placeholder="e.g. What are the functions of the NIST Cybersecurity Framework?",
)
ask_col, clear_col = st.columns([1, 1])
with ask_col:
    ask_clicked = st.button("🔍 Ask", use_container_width=True)
with clear_col:
    if st.button("🧹 Clear conversation", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

if ask_clicked and question.strip():
    with st.spinner("Retrieving context and generating answer..."):
        result = engine.answer(
            question=question,
            model=selected_model,
            history=st.session_state.chat_history,
            top_k=top_k,
        )
    st.session_state.chat_history.append((question, result["answer"]))
    st.markdown("### 🧠 Answer")
    st.write(result["answer"])
    if result.get("sources"):
        st.markdown("**Sources used:** " + ", ".join(f"`{s}`" for s in result["sources"]))
    if result.get("retrieved_chunks"):
        with st.expander("Show retrieved context chunks"):
            for i, chunk in enumerate(result["retrieved_chunks"], start=1):
                st.markdown(
                    f"**Chunk {i}** - source: `{chunk['source']}` "
                    f"(similarity: {chunk['score']:.3f})"
                )
                st.text(chunk["text"])
                st.divider()

if st.session_state.chat_history:
    st.markdown("---")
    st.markdown("### 💬 Conversation history")
    for q, a in st.session_state.chat_history[::-1]:
        st.markdown(f"**Q:** {q}")
        st.markdown(f"**A:** {a}")
        st.markdown("")
