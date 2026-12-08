"""
QualityGuard AI - Document Loader
Handles PDF, TXT and CSV ingestion into text chunks.
"""
import os
import csv
import logging
from pathlib import Path
from typing import List, Dict

logger = logging.getLogger(__name__)

CHUNK_SIZE = 800        # characters
CHUNK_OVERLAP = 100     # characters


def load_document(file_path: str, file_type: str | None = None) -> List[Dict]:
    """
    Load a document and split it into overlapping text chunks.
    Returns a list of dicts: {text, source, chunk_index, metadata}
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = file_type or path.suffix.lstrip(".").lower()

    if ext == "pdf":
        raw_text = _load_pdf(file_path)
    elif ext == "txt":
        raw_text = _load_txt(file_path)
    elif ext == "csv":
        raw_text = _load_csv(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    chunks = _split_text(raw_text)
    return [
        {
            "text":        chunk,
            "source":      path.name,
            "file_path":   str(path),
            "chunk_index": i,
            "metadata":    {"source": path.name, "chunk": i},
        }
        for i, chunk in enumerate(chunks)
    ]


def _load_pdf(path: str) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(path)
        pages = [p.extract_text() or "" for p in reader.pages]
        return "\n\n".join(pages)
    except ImportError:
        logger.warning("pypdf not installed — cannot load PDF")
        return ""


def _load_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _load_csv(path: str) -> str:
    """Convert CSV to a readable text format."""
    lines = []
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i > 500:  # cap large CSVs
                lines.append("... (truncated)")
                break
            lines.append(", ".join(f"{k}: {v}" for k, v in row.items()))
    return "\n".join(lines)


def _split_text(text: str) -> List[str]:
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk)
        start = end - CHUNK_OVERLAP
    return chunks
