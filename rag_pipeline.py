"""
rag_pipeline.py
───────────────
Core RAG pipeline using Groq (Llama 3) + HuggingFace embeddings + FAISS.
"""

import os
import tempfile
from typing import List, Tuple

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.documents import Document

import config


PROMPT_TEMPLATE = """You are a helpful AI assistant that answers questions based strictly
on the provided document context. Be concise, accurate, and mention the source when possible.

If the answer is not found in the context, say:
"I couldn't find this information in the uploaded documents."

Context from documents:
{context}

Previous conversation:
{chat_history}

Question: {question}

Answer:"""


class RAGPipeline:

    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("Groq API key is required.")

        os.environ["GROQ_API_KEY"] = api_key

        # Local embeddings — no API needed
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # Groq LLM — Llama 3
        self.llm = ChatGroq(
            model=config.LLM_MODEL,
            groq_api_key=api_key,
            temperature=0.3,
        )

        self.vector_store = None
        self.retriever = None
        self.chain = None
        self.processed_files: List[str] = []

    def load_pdfs(self, uploaded_files) -> List[Document]:
        all_documents = []
        for uploaded_file in uploaded_files:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(uploaded_file.read())
                tmp_path = tmp.name
            try:
                loader = PyPDFLoader(tmp_path)
                documents = loader.load()
                for doc in documents:
                    doc.metadata["source_file"] = uploaded_file.name
                all_documents.extend(documents)
                self.processed_files.append(uploaded_file.name)
            finally:
                os.unlink(tmp_path)
        return all_documents

    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        return splitter.split_documents(documents)

    def build_vector_store(self, chunks: List[Document]):
        self.vector_store = FAISS.from_documents(
            documents=chunks,
            embedding=self.embeddings
        )
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": config.MAX_RETRIEVAL_DOCS}
        )

    def build_chain(self):
        prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
        retriever = self.retriever

        def get_context(inputs):
            docs = retriever.invoke(inputs["question"])
            return self._format_docs(docs)

        self.chain = (
            {
                "context": get_context,
                "chat_history": lambda x: x["chat_history"],
                "question": lambda x: x["question"],
            }
            | prompt
            | self.llm
            | StrOutputParser()
        )

    @staticmethod
    def _format_docs(docs: List[Document]) -> str:
        return "\n\n".join(
            f"[Source: {doc.metadata.get('source_file', 'Unknown')} "
            f"| Page {int(doc.metadata.get('page', 0)) + 1}]\n{doc.page_content}"
            for doc in docs
        )

    def ingest(self, uploaded_files) -> int:
        documents = self.load_pdfs(uploaded_files)
        chunks = self.chunk_documents(documents)
        self.build_vector_store(chunks)
        self.build_chain()
        return len(chunks)

    def add_documents(self, uploaded_files) -> int:
        documents = self.load_pdfs(uploaded_files)
        chunks = self.chunk_documents(documents)
        new_store = FAISS.from_documents(chunks, self.embeddings)
        self.vector_store.merge_from(new_store)
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": config.MAX_RETRIEVAL_DOCS}
        )
        self.build_chain()
        return len(chunks)

    def query(self, user_question: str, chat_history: str = "") -> Tuple[str, List[Document]]:
        if not self.chain:
            raise ValueError("Pipeline not initialized. Please upload documents first.")
        source_docs = self.retriever.invoke(user_question)
        answer = self.chain.invoke({
            "question": user_question,
            "chat_history": chat_history
        })
        return answer, source_docs

    @property
    def is_ready(self) -> bool:
        return self.chain is not None
