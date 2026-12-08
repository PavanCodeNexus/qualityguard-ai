"""
QualityGuard AI - RAG Retrieval Service
Ties together document loading, embedding, vector store, and Gemini Q&A.
"""
import logging
from typing import List, Dict, Any
from backend.config import Config
from backend.rag.embeddings import embed_query, embed_texts
from backend.rag.vector_store import query_similar, add_documents, get_document_count
from backend.rag.document_loader import load_document
from backend.services.gemini_client import get_gemini_client

logger = logging.getLogger(__name__)

RAG_SYSTEM_PROMPT = """You are QualityGuard Assistant, an AI expert in manufacturing
quality control. Answer questions using the provided context documents and production data.
If the context does not contain relevant information, say so clearly.
Never fabricate manufacturing standards or specifications.
Always cite your sources when referencing documentation."""


def index_document(file_path: str, file_type: str | None = None) -> int:
    """Load, embed, and store a document. Returns chunk count."""
    chunks = load_document(file_path, file_type)
    if not chunks:
        return 0
    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)
    count = add_documents(chunks, embeddings, Config.CHROMA_DB_PATH)
    return count


def retrieve_context(query: str, n_results: int = 4) -> List[Dict[str, Any]]:
    """Retrieve top-n relevant chunks for a query."""
    if get_document_count(Config.CHROMA_DB_PATH) == 0:
        return []
    q_emb = embed_query(query)
    return query_similar(q_emb, n_results, Config.CHROMA_DB_PATH)


def rag_chat(query: str, production_context: str = "",
             chat_history: List[Dict] | None = None) -> Dict[str, Any]:
    """
    Full RAG pipeline: retrieve relevant docs → build augmented prompt → Gemini answer.
    """
    # 1. Retrieve relevant context
    retrieved = retrieve_context(query, n_results=4)
    rag_text = "\n\n---\n\n".join(
        f"[Source: {r['source']}]\n{r['text']}" for r in retrieved
    ) if retrieved else "No documents currently indexed."

    # 2. Build history string
    history_str = ""
    if chat_history:
        for msg in chat_history[-6:]:  # last 3 turns
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_str += f"\n{role.upper()}: {content}"

    # 3. Augmented prompt
    prompt = f"""
CONVERSATION HISTORY:{history_str}

PRODUCTION DATA CONTEXT:
{production_context or "No live production data provided."}

KNOWLEDGE BASE CONTEXT:
{rag_text}

USER QUESTION: {query}

Instructions:
- Answer based on the provided context above.
- If referencing knowledge base documents, mention the source name.
- If production data is provided, relate your answer to current readings.
- Be specific and actionable.
- Do not fabricate sensor values or standards not present in the context.
"""
    gemini = get_gemini_client()
    answer = gemini.generate_text(prompt, system_instruction=RAG_SYSTEM_PROMPT, temperature=0.4)

    return {
        "answer":    answer,
        "sources":   [{"source": r["source"], "relevance": r["relevance"]} for r in retrieved],
        "has_context": len(retrieved) > 0,
        "model_used": gemini.active_model,
    }
