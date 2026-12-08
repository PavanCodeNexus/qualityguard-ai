"""
Flask API Routes - AI Assistant (RAG Chat) and Document Upload
"""
import os
import json
import logging
from datetime import datetime
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from backend.models import db, UploadedDocument
from backend.rag.retrieval import rag_chat, index_document
from backend.config import Config
from backend.services.sensor_service import generate_latest_readings

assistant_bp = Blueprint("assistant", __name__)
logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = Config.ALLOWED_UPLOAD_EXTENSIONS


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@assistant_bp.route("/api/assistant/chat", methods=["POST"])
def chat():
    """
    POST body: {
        "message": "...",
        "history": [{"role": "user|assistant", "content": "..."}],
        "include_live_data": true
    }
    """
    data = request.get_json(force=True)
    message  = data.get("message", "").strip()
    history  = data.get("history", [])
    use_live = data.get("include_live_data", True)

    if not message:
        return jsonify({"error": "message is required"}), 400

    production_context = ""
    if use_live:
        try:
            readings = generate_latest_readings()
            production_context = "LIVE SENSOR READINGS (simulated):\n"
            for r in readings[:3]:
                production_context += (
                    f"\nMachine {r['machine_id']} ({r['machine_name']}):\n"
                    f"  Temperature: {r['temperature']}°C | Pressure: {r['pressure']} bar | "
                    f"  Vibration: {r['vibration']} mm/s | Speed: {r['speed']} RPM\n"
                )
        except Exception as e:
            logger.warning(f"Could not load live sensor data: {e}")

    try:
        result = rag_chat(message, production_context, history)
        return jsonify({
            "answer":       result["answer"],
            "sources":      result["sources"],
            "has_context":  result["has_context"],
            "model_used":   result.get("model_used"),
            "timestamp":    datetime.utcnow().isoformat(),
        })
    except Exception as exc:
        logger.error(f"Chat error: {exc}", exc_info=True)
        return jsonify({"error": str(exc)}), 500


@assistant_bp.route("/api/documents/upload", methods=["POST"])
def upload_document():
    """Upload and index a document for RAG retrieval."""
    if "file" not in request.files:
        return jsonify({"error": "No file part in request"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400
    if not _allowed_file(file.filename):
        return jsonify({"error": f"File type not allowed. Supported: {ALLOWED_EXTENSIONS}"}), 400

    upload_dir = Config.UPLOAD_FOLDER
    os.makedirs(upload_dir, exist_ok=True)
    filename = secure_filename(file.filename)
    file_path = os.path.join(upload_dir, filename)
    file.save(file_path)
    file_size = os.path.getsize(file_path)
    file_ext  = filename.rsplit(".", 1)[1].lower()

    # Index the document
    try:
        chunk_count = index_document(file_path, file_ext)
        is_indexed = True
    except Exception as exc:
        logger.error(f"Indexing failed: {exc}")
        chunk_count = 0
        is_indexed = False

    # Persist metadata
    description = request.form.get("description", "")
    doc = UploadedDocument(
        filename          = filename,
        original_filename = file.filename,
        file_type         = file_ext,
        file_size         = file_size,
        file_path         = file_path,
        description       = description,
        is_indexed        = is_indexed,
        chunk_count       = chunk_count,
        uploaded_by       = request.form.get("uploaded_by", "anonymous"),
    )
    db.session.add(doc)
    db.session.commit()

    return jsonify({
        "document_id":  doc.id,
        "filename":     filename,
        "file_type":    file_ext,
        "file_size":    file_size,
        "chunk_count":  chunk_count,
        "is_indexed":   is_indexed,
        "message":      f"Document uploaded and {'indexed' if is_indexed else 'stored (indexing failed)'} successfully.",
    })


@assistant_bp.route("/api/documents", methods=["GET"])
def list_documents():
    docs = UploadedDocument.query.order_by(UploadedDocument.uploaded_at.desc()).all()
    return jsonify([d.to_dict() for d in docs])
