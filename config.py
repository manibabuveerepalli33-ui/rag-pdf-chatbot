import os
from dotenv import load_dotenv

load_dotenv()

# ── API Configuration ──────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# ── Model Configuration ────────────────────────────────────────────
LLM_MODEL = "llama-3.1-8b-instant"   # Fast, free, works globally via Groq

# ── RAG Pipeline Configuration ─────────────────────────────────────
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
MAX_RETRIEVAL_DOCS = 4

# ── App Configuration ──────────────────────────────────────────────
APP_TITLE = "RAG PDF Chatbot"
APP_ICON = "🤖"
APP_DESCRIPTION = "Upload PDFs and ask questions — powered by Llama 3 + LangChain + FAISS"
