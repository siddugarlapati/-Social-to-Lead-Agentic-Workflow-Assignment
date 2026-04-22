"""
RAG Pipeline for AutoStream Agent.

Uses FAISS vector store with Ollama embeddings for semantic retrieval
from the AutoStream knowledge base.
"""

import os
import json
import numpy as np
from typing import List, Tuple
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


# paths
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
KB_MD_PATH = os.path.join(BASE_DIR, "knowledge_base.md")
KB_JSON_PATH = os.path.join(BASE_DIR, "knowledge_base.json")
FAISS_INDEX_DIR = os.path.join(BASE_DIR, "faiss_index")


def load_knowledge_documents() -> List[Document]:
    """Load and chunk the knowledge base into documents."""
    documents = []

    # load markdown knowledge base
    if os.path.exists(KB_MD_PATH):
        with open(KB_MD_PATH, "r") as f:
            md_content = f.read()
        # split by sections
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n## ", "\n### ", "\n\n", "\n", " "]
        )
        chunks = splitter.split_text(md_content)
        for i, chunk in enumerate(chunks):
            documents.append(Document(
                page_content=chunk.strip(),
                metadata={"source": "knowledge_base.md", "chunk_id": i}
            ))

    # also load JSON knowledge base as backup
    if os.path.exists(KB_JSON_PATH):
        with open(KB_JSON_PATH, "r") as f:
            kb_data = json.load(f)

        # pricing plans
        for plan in kb_data.get("pricing", []):
            plan_text = f"{plan['plan']} - {plan['price']}: {plan['videos']}, {plan['resolution']}. "
            plan_text += f"Features: {', '.join(plan.get('features', []))}"
            documents.append(Document(
                page_content=plan_text,
                metadata={"source": "knowledge_base.json", "type": "pricing"}
            ))

        # policies
        for policy in kb_data.get("policies", []):
            policy_text = f"{policy['policy']}: {policy['description']}. {policy['details']}"
            documents.append(Document(
                page_content=policy_text,
                metadata={"source": "knowledge_base.json", "type": "policy"}
            ))

    return documents


class RAGPipeline:
    """RAG pipeline using FAISS + Ollama embeddings."""

    def __init__(self, model_name: str = "llama3.2:3b"):
        self.embeddings = OllamaEmbeddings(
            model=model_name,
            base_url="http://localhost:11434"
        )
        self.vector_store = None
        self._initialize()

    def _initialize(self):
        """Build or load the FAISS index."""
        # try loading existing index
        if os.path.exists(FAISS_INDEX_DIR):
            try:
                self.vector_store = FAISS.load_local(
                    FAISS_INDEX_DIR,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                print("[RAG] Loaded existing FAISS index")
                return
            except Exception as e:
                print(f"[RAG] Could not load index: {e}, rebuilding...")

        # build fresh index
        self._build_index()

    def _build_index(self):
        """Build FAISS index from knowledge base documents."""
        documents = load_knowledge_documents()
        if not documents:
            print("[RAG] Warning: No documents found in knowledge base")
            return

        print(f"[RAG] Building FAISS index from {len(documents)} chunks...")
        self.vector_store = FAISS.from_documents(documents, self.embeddings)

        # save index to disk for reuse
        try:
            self.vector_store.save_local(FAISS_INDEX_DIR)
            print(f"[RAG] Index saved to {FAISS_INDEX_DIR}")
        except Exception as e:
            print(f"[RAG] Could not save index: {e}")

    def retrieve(self, query: str, top_k: int = 3) -> str:
        """Retrieve relevant context for a query."""
        if self.vector_store is None:
            return "No knowledge base available."

        try:
            results = self.vector_store.similarity_search(query, k=top_k)
            if not results:
                return "No relevant information found."

            # combine retrieved chunks
            context_parts = []
            for i, doc in enumerate(results):
                context_parts.append(doc.page_content)

            return "\n\n".join(context_parts)

        except Exception as e:
            print(f"[RAG] Retrieval error: {e}")
            return "Error retrieving information."

    def rebuild_index(self):
        """Force rebuild the index."""
        self._build_index()


# singleton instance
_rag_instance = None

def get_rag_pipeline() -> RAGPipeline:
    """Get or create the RAG pipeline singleton."""
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = RAGPipeline()
    return _rag_instance
