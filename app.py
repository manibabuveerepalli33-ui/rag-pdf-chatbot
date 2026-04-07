"""
app.py
──────
Streamlit frontend for the RAG PDF Chatbot.

Run with:
    streamlit run app.py
"""

import streamlit as st
from rag_pipeline import RAGPipeline
import config

# ── Page Configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title=config.APP_TITLE,
    page_icon=config.APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #1a73e8;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #666;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }
    .source-box {
        background-color: #f8f9fa;
        border-left: 3px solid #1a73e8;
        padding: 0.7rem 1rem;
        margin: 0.4rem 0;
        border-radius: 0 6px 6px 0;
        font-size: 0.85rem;
        color: #444;
    }
    .status-ready {
        background-color: #e6f4ea;
        color: #137333;
        padding: 0.4rem 0.8rem;
        border-radius: 6px;
        font-weight: 500;
        font-size: 0.85rem;
    }
    .status-not-ready {
        background-color: #fce8e6;
        color: #c5221f;
        padding: 0.4rem 0.8rem;
        border-radius: 6px;
        font-weight: 500;
        font-size: 0.85rem;
    }
    .stChatMessage { border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


# ── Session State Initialization ───────────────────────────────────────────────
def init_session_state():
    defaults = {
        "pipeline": None,
        "chat_history": [],       # List of {"role": "user"/"assistant", "content": str}
        "processed_files": [],
        "api_key_set": False,
        "total_chunks": 0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session_state()


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")

    # API Key Input
    st.markdown("### 🔑 Groq API Key")
    api_key = st.text_input(
        "Enter your Groq API key",
        type="password",
        placeholder="AIza...",
        help="Get your free key at console.groq.com"
    )

    if api_key:
        if not st.session_state.api_key_set or st.session_state.pipeline is None:
            try:
                st.session_state.pipeline = RAGPipeline(api_key=api_key)
                st.session_state.api_key_set = True
                st.success("✅ API key accepted!")
            except Exception as e:
                st.error(f"❌ Invalid API key: {e}")
                st.session_state.api_key_set = False

    st.markdown("---")

    # PDF Upload
    st.markdown("### 📄 Upload PDF Documents")
    uploaded_files = st.file_uploader(
        "Choose one or more PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        help="You can upload multiple PDFs at once"
    )

    if uploaded_files and st.session_state.api_key_set:
        # Check for new files not yet processed
        new_files = [f for f in uploaded_files if f.name not in st.session_state.processed_files]

        if new_files:
            with st.spinner(f"🔄 Processing {len(new_files)} PDF(s)..."):
                try:
                    pipeline = st.session_state.pipeline

                    if pipeline.is_ready:
                        # Add to existing store
                        chunks = pipeline.add_documents(new_files)
                    else:
                        # First ingestion
                        chunks = pipeline.ingest(new_files)

                    st.session_state.processed_files.extend([f.name for f in new_files])
                    st.session_state.total_chunks += chunks
                    st.success(f"✅ Processed! Created {chunks} text chunks.")

                except Exception as e:
                    st.error(f"❌ Error processing PDFs: {e}")

    elif uploaded_files and not st.session_state.api_key_set:
        st.warning("⚠️ Please enter your API key first.")

    # Loaded Files List
    if st.session_state.processed_files:
        st.markdown("---")
        st.markdown("### 📚 Loaded Documents")
        for fname in st.session_state.processed_files:
            st.markdown(f"✅ `{fname}`")
        st.markdown(f"*Total chunks indexed: **{st.session_state.total_chunks}***")

    st.markdown("---")

    # Clear Chat Button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    # Pipeline Status
    st.markdown("---")
    st.markdown("### 📊 Pipeline Status")
    if st.session_state.pipeline and st.session_state.pipeline.is_ready:
        st.markdown('<div class="status-ready">🟢 Ready to chat</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-not-ready">🔴 Upload PDFs to begin</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        "**Stack:** Google Gemini · LangChain · FAISS · Streamlit\n\n"
        "[Get Groq API Key](https://console.groq.com)",
        unsafe_allow_html=False
    )


# ── Main Chat Area ─────────────────────────────────────────────────────────────
st.markdown('<div class="main-header">🤖 RAG PDF Chatbot</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Upload your PDFs in the sidebar, then ask anything about them.</div>',
    unsafe_allow_html=True
)

# Display pipeline not ready banner
if not (st.session_state.pipeline and st.session_state.pipeline.is_ready):
    st.info("👈 **Get started:** Enter your Gemini API key and upload at least one PDF in the sidebar.")

# ── Chat History Display ───────────────────────────────────────────────────────
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Show sources for assistant messages
        if message["role"] == "assistant" and message.get("sources"):
            with st.expander(f"📎 View {len(message['sources'])} source chunk(s)"):
                for i, source in enumerate(message["sources"], 1):
                    file_name = source.metadata.get("source_file", "Unknown file")
                    page_num  = source.metadata.get("page", "?")
                    excerpt   = source.page_content[:300].strip().replace("\n", " ")
                    st.markdown(
                        f'<div class="source-box">'
                        f'<strong>Source {i}:</strong> {file_name} — Page {int(page_num) + 1}<br>'
                        f'<em>"{excerpt}..."</em>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

# ── Chat Input ─────────────────────────────────────────────────────────────────
if prompt := st.chat_input(
    "Ask a question about your documents...",
    disabled=not (st.session_state.pipeline and st.session_state.pipeline.is_ready)
):
    # Display user message
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("🔍 Searching documents and generating answer..."):
            try:
                history_text = "\n".join(
                    f"{m['role'].capitalize()}: {m['content']}"
                    for m in st.session_state.chat_history[-6:]
                    if m["role"] in ["user", "assistant"]
                )
                answer, sources = st.session_state.pipeline.query(prompt, history_text)
                st.markdown(answer)

                # Show source citations
                if sources:
                    with st.expander(f"📎 View {len(sources)} source chunk(s)"):
                        for i, source in enumerate(sources, 1):
                            file_name = source.metadata.get("source_file", "Unknown file")
                            page_num  = source.metadata.get("page", "?")
                            excerpt   = source.page_content[:300].strip().replace("\n", " ")
                            st.markdown(
                                f'<div class="source-box">'
                                f'<strong>Source {i}:</strong> {file_name} — Page {int(page_num) + 1}<br>'
                                f'<em>"{excerpt}..."</em>'
                                f'</div>',
                                unsafe_allow_html=True
                            )

                # Save to history
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as e:
                error_msg = f"❌ Error generating response: {str(e)}"
                st.error(error_msg)
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": error_msg,
                    "sources": []
                })
