# 🤖 RAG PDF Chatbot

A production-ready **Retrieval-Augmented Generation (RAG)** chatbot that lets you upload multiple PDF documents and ask questions about them using natural language — powered by **Google Gemini**, **LangChain**, **FAISS**, and **Streamlit**.

---

## 🎯 What It Does

Upload any PDF (research papers, contracts, manuals, reports) and the chatbot will:
- **Extract** and **chunk** the document text intelligently
- **Embed** each chunk using Google's embedding model and store it in a FAISS vector index
- **Retrieve** the most relevant chunks when you ask a question
- **Generate** a grounded, accurate answer using Gemini — with source citations

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        INGESTION PIPELINE                    │
│                                                              │
│  PDF Files → PyPDFLoader → RecursiveTextSplitter → Chunks   │
│      └──────────────────────────────────────────────────┐   │
│                                                          ▼   │
│                                          Google Embeddings   │
│                                                    │         │
│                                                    ▼         │
│                                            FAISS Index       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                        QUERY PIPELINE                        │
│                                                              │
│  User Question → Embed → FAISS Similarity Search            │
│                               │                             │
│                               ▼                             │
│                     Top-K Relevant Chunks                    │
│                               │                             │
│                               ▼                             │
│              Gemini 1.5 Flash (with chat memory)             │
│                               │                             │
│                               ▼                             │
│              Answer + Source Citations → Streamlit UI        │
└─────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

| Feature | Details |
|---|---|
| 📄 Multi-PDF Support | Upload and query across multiple documents simultaneously |
| 💬 Conversational Memory | Remembers previous turns in the conversation |
| 📎 Source Citations | Every answer shows which document page it came from |
| ➕ Incremental Ingestion | Add new PDFs to an existing session without restarting |
| 🔒 Secure Key Handling | API key entered at runtime, never stored in code |
| ⚡ Fast Retrieval | FAISS in-memory vector search with sub-second latency |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **LLM** | Google Gemini 1.5 Flash |
| **Embeddings** | Google `embedding-001` model |
| **Vector Store** | FAISS (Facebook AI Similarity Search) |
| **Orchestration** | LangChain (ConversationalRetrievalChain) |
| **PDF Parsing** | PyPDF |
| **Frontend** | Streamlit |

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/rag-pdf-chatbot.git
cd rag-pdf-chatbot
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up your API key
```bash
cp .env.example .env
# Edit .env and add your Gemini API key
```

Get a free Gemini API key at → **https://aistudio.google.com/app/apikey**

### 5. Run the app
```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## 📖 Usage

1. Enter your **Gemini API key** in the sidebar
2. **Upload one or more PDFs** using the file uploader
3. Wait for the processing confirmation (chunking + embedding)
4. **Ask questions** in the chat input at the bottom
5. View **source citations** by clicking the expander under each answer

---

## ⚙️ Configuration

All settings are in `config.py`:

| Parameter | Default | Description |
|---|---|---|
| `LLM_MODEL` | `gemini-1.5-flash` | Gemini model to use |
| `CHUNK_SIZE` | `1000` | Characters per text chunk |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `MAX_RETRIEVAL_DOCS` | `4` | Number of chunks retrieved per query |

---

## 📁 Project Structure

```
rag-pdf-chatbot/
├── app.py              # Streamlit frontend
├── rag_pipeline.py     # Core RAG logic
├── config.py           # Configuration settings
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── .gitignore          # Git ignore rules
└── sample_docs/        # Place test PDFs here
```

---

## 🔮 Possible Extensions

- [ ] Persist FAISS index to disk for cross-session memory
- [ ] Add support for Word (.docx) and text files
- [ ] Deploy to Google Cloud Run or Streamlit Cloud
- [ ] Add re-ranking for improved retrieval precision
- [ ] Integrate LangSmith for observability and tracing

---

## 👤 Author

**Manibabu Veerepalli** — Generative AI Engineer  
[LinkedIn](https://linkedin.com/in/YOUR_PROFILE) · [GitHub](https://github.com/YOUR_USERNAME)

---

## 📄 License

MIT License — feel free to use, modify, and distribute.
