"""
QualityGuard AI - ChromaDB Vector Store
"""
import logging
from typing import List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

_chroma_client = None
_collection = None
COLLECTION_NAME = "qualityguard_docs"


def _get_collection(chroma_path: str):
    global _chroma_client, _collection
    if _collection is not None:
        return _collection
    try:
        import chromadb
        from chromadb.config import Settings
        Path(chroma_path).mkdir(parents=True, exist_ok=True)
        _chroma_client = chromadb.PersistentClient(path=chroma_path)
        _collection = _chroma_client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(f"[VectorStore] ChromaDB collection ready: {chroma_path}")
    except ImportError:
        logger.error("[VectorStore] chromadb not installed")
        raise
    return _collection


def add_documents(chunks: List[Dict], embeddings: List[List[float]],
                  chroma_path: str) -> int:
    """Add document chunks with their embeddings to ChromaDB."""
    col = _get_collection(chroma_path)
    ids = [f"{c['source']}__chunk_{c['chunk_index']}" for c in chunks]
    texts = [c["text"] for c in chunks]
    metas = [c.get("metadata", {}) for c in chunks]

    # ChromaDB upsert (idempotent)
    col.upsert(ids=ids, documents=texts, embeddings=embeddings, metadatas=metas)
    logger.info(f"[VectorStore] Upserted {len(chunks)} chunks")
    return len(chunks)


def query_similar(query_embedding: List[float], n_results: int = 5,
                  chroma_path: str = "./data/chroma_db") -> List[Dict[str, Any]]:
    """Return the top-n most similar chunks."""
    col = _get_collection(chroma_path)
    if col.count() == 0:
        return []
    results = col.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, col.count()),
        include=["documents", "metadatas", "distances"],
    )
    output = []
    docs      = results.get("documents", [[]])[0]
    metas     = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    for doc, meta, dist in zip(docs, metas, distances):
        output.append({
            "text":       doc,
            "source":     meta.get("source", "unknown"),
            "relevance":  round(1 - dist, 4),  # cosine similarity
        })
    return output


def get_document_count(chroma_path: str = "./data/chroma_db") -> int:
    try:
        col = _get_collection(chroma_path)
        return col.count()
    except Exception:
        return 0


def delete_document(source_name: str, chroma_path: str = "./data/chroma_db"):
    """Remove all chunks from a specific source document."""
    col = _get_collection(chroma_path)
    col.delete(where={"source": source_name})
    logger.info(f"[VectorStore] Deleted chunks for source: {source_name}")
