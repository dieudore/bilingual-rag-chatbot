import uuid
import streamlit as st
from db_manager import (
    ensure_session,
    update_session_title,
    log_message,
    get_all_sessions,
    get_session_history,
)
from rag_engine import ingest_uploaded_file, generate_bilingual_response

st.set_page_config(page_title="Bilingual RAG Assistant", page_icon="🌐", layout="wide")

# Initialize session ID
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    ensure_session(st.session_state.session_id)

# --- Sidebar: Document Upload & Session History ---
with st.sidebar:
    st.header("🌐 Settings & Knowledge Base")

    language_choice = st.selectbox(
        "Response Language / Langue de réponse",
        options=["Auto", "English", "French"],
        index=0,
    )

    uploaded_files = st.file_uploader(
        "Upload Documents (PDF, TXT)",
        type=["pdf", "txt"],
        accept_multiple_files=True,
    )

    if st.button("Index Documents", use_container_width=True) and uploaded_files:
        with st.spinner("Chunking and embedding documents..."):
            total_chunks = 0
            for file in uploaded_files:
                total_chunks += ingest_uploaded_file(file)
        st.success(f"Indexed {total_chunks} chunks into ChromaDB!")

    st.divider()
    st.subheader("💬 Chat Sessions (MySQL)")

    if st.button("+ New Chat Session", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        ensure_session(st.session_state.session_id)
        st.rerun()

    sessions = get_all_sessions()
    for sess in sessions:
        label = f"{sess['title'][:32]}..." if len(sess["title"]) > 32 else sess["title"]
        if st.button(label, key=sess["session_id"], use_container_width=True):
            st.session_state.session_id = sess["session_id"]
            st.rerun()

# --- Main Chat Interface ---
st.title("Bilingual Context-Aware AI Chatbot")
st.caption("Ask questions in English or French grounded in your uploaded documents.")

history = get_session_history(st.session_state.session_id)

# Render existing messages from MySQL
for msg in history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            st.caption(f"📄 Sources: {msg['sources']}")

# Handle new user input
if user_query := st.chat_input("Ask a question in English or French / Posez votre question..."):
    # Update session title on first message
    if len(history) == 0:
        update_session_title(st.session_state.session_id, user_query)

    # Display and log user message
    with st.chat_message("user"):
        st.markdown(user_query)
    log_message(st.session_state.session_id, "user", language_choice, user_query)

    # Generate and log assistant response
    with st.chat_message("assistant"):
        with st.spinner("Searching documents & generating answer..."):
            answer, sources = generate_bilingual_response(
                query=user_query,
                chat_history=history,
                target_language=language_choice,
            )
        st.markdown(answer)
        if sources:
            st.caption(f"📄 Sources: {', '.join(sources)}")

    log_message(
        st.session_state.session_id, "assistant", language_choice, answer, sources
    )
    st.rerun()