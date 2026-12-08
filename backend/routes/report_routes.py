"""
Flask API Routes - Reports generation (PDF + CSV)
"""
import os
import csv
import json
import logging
from datetime import datetime
from io import StringIO, BytesIO
from flask import Blueprint, jsonify, send_file, request
from backend.models import (
    db, ProductionBatch, Machine, DefectPrediction,
    AnomalyAlert, AIRecommendation,
)
from backend.config import Config

reports_bp = Blueprint("reports", __name__)
logger = logging.getLogger(__name__)


@reports_bp.route("/api/reports", methods=["GET"])
def list_reports():
    """List generated report files."""
    reports_dir = Config.REPORTS_DIR
    os.makedirs(reports_dir, exist_ok=True)
    files = [
        {"filename": f, "size": os.path.getsize(os.path.join(reports_dir, f)),
         "created": datetime.fromtimestamp(
             os.path.getctime(os.path.join(reports_dir, f))).isoformat()}
        for f in os.listdir(reports_dir)
        if f.endswith((".pdf", ".csv"))
    ]
    return jsonify(files)


@reports_bp.route("/api/reports/generate/csv", methods=["POST"])
def generate_csv_report():
    """Generate a CSV production quality report and return it as a download."""
    data = request.get_json(force=True) or {}
    limit = data.get("limit", 100)

    batches = ProductionBatch.query.order_by(
        ProductionBatch.created_at.desc()).limit(limit).all()
    predictions = DefectPrediction.query.order_by(
        DefectPrediction.timestamp.desc()).limit(limit).all()
    alerts = AnomalyAlert.query.order_by(
        AnomalyAlert.timestamp.desc()).limit(50).all()

    si = StringIO()
    writer = csv.writer(si)

    # --- Production Summary ---
    writer.writerow(["QUALITYGUARD AI — PRODUCTION QUALITY REPORT"])
    writer.writerow(["Generated:", datetime.utcnow().isoformat()])
    writer.writerow([])

    writer.writerow(["=== PRODUCTION BATCHES ==="])
    writer.writerow(["Batch ID", "Machine ID", "Product Type", "Total Units",
                     "Good Units", "Defective Units", "Defect Rate %", "Quality Score", "Status", "Start Time"])
    for b in batches:
        writer.writerow([b.batch_id, b.machine_id, b.product_type,
                         b.total_units, b.good_units, b.defective_units,
                         b.defect_rate, b.quality_score, b.status,
                         b.start_time.isoformat() if b.start_time else ""])
    writer.writerow([])

    writer.writerow(["=== DEFECT PREDICTIONS ==="])
    writer.writerow(["ID", "Defect Probability", "Risk Level", "Confidence", "Model Version", "Timestamp"])
    for p in predictions:
        writer.writerow([p.id, p.defect_probability, p.risk_level,
                         p.confidence_score, p.model_version,
                         p.timestamp.isoformat()])
    writer.writerow([])

    writer.writerow(["=== ANOMALY ALERTS ==="])
    writer.writerow(["ID", "Severity", "Parameter", "Actual Value", "Expected Range",
                     "Description", "Resolved", "Timestamp"])
    for a in alerts:
        writer.writerow([a.id, a.severity, a.parameter, a.actual_value,
                         a.expected_range, a.description, a.is_resolved,
                         a.timestamp.isoformat()])

    output = si.getvalue().encode("utf-8")
    filename = f"qualityguard_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    report_path = os.path.join(Config.REPORTS_DIR, filename)
    os.makedirs(Config.REPORTS_DIR, exist_ok=True)
    with open(report_path, "wb") as f:
        f.write(output)

    return send_file(
        BytesIO(output),
        mimetype="text/csv",
        as_attachment=True,
        download_name=filename,
    )


@reports_bp.route("/api/reports/generate/pdf", methods=["POST"])
def generate_pdf_report():
    """Generate a professional PDF quality report."""
    try:
        from fpdf import FPDF
    except ImportError:
        return jsonify({"error": "fpdf2 not installed. Run: pip install fpdf2"}), 500

    data = request.get_json(force=True) or {}

    batches     = ProductionBatch.query.order_by(ProductionBatch.created_at.desc()).limit(20).all()
    predictions = DefectPrediction.query.order_by(DefectPrediction.timestamp.desc()).limit(10).all()
    alerts      = AnomalyAlert.query.filter_by(is_resolved=False).limit(10).all()
    recs        = AIRecommendation.query.order_by(AIRecommendation.timestamp.desc()).limit(5).all()

    total_units    = sum(b.total_units for b in batches)
    defective      = sum(b.defective_units for b in batches)
    defect_rate    = (defective / total_units * 100) if total_units > 0 else 0.0
    avg_quality    = (sum(b.quality_score for b in batches) / len(batches)) if batches else 95.0

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_fill_color(15, 25, 50)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 15, "QualityGuard AI — Production Quality Report", fill=True, ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", ln=True, align="C")
    pdf.ln(5)

    # Executive Summary
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "Executive Summary", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7,
        f"Production Batches Analysed: {len(batches)}\n"
        f"Total Units: {total_units:,}\n"
        f"Defective Units: {defective:,}\n"
        f"Defect Rate: {defect_rate:.2f}%\n"
        f"Average Quality Score: {avg_quality:.1f}/100\n"
        f"Active Anomaly Alerts: {len(alerts)}"
    )
    pdf.ln(5)

    # Defect Predictions table
    if predictions:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Recent Defect Predictions", ln=True)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(40, 8, "Date", border=1, fill=True)
        pdf.cell(50, 8, "Defect Probability", border=1, fill=True)
        pdf.cell(40, 8, "Risk Level", border=1, fill=True)
        pdf.cell(50, 8, "Confidence", border=1, fill=True, ln=True)
        pdf.set_font("Helvetica", "", 10)
        for p in predictions:
            pdf.cell(40, 7, p.timestamp.strftime("%Y-%m-%d"), border=1)
            pdf.cell(50, 7, f"{p.defect_probability:.1%}", border=1)
            pdf.cell(40, 7, p.risk_level, border=1)
            pdf.cell(50, 7, f"{p.confidence_score:.1%}", border=1, ln=True)
        pdf.ln(5)

    # AI Recommendations
    if recs:
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "AI Recommendations", ln=True)
        pdf.set_font("Helvetica", "", 11)
        for rec in recs:
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 8, f"[{rec.priority.upper()}] {rec.title}", ln=True)
            pdf.set_font("Helvetica", "", 10)
            if rec.description:
                pdf.multi_cell(0, 6, rec.description[:300])
            pdf.ln(3)

    buf = BytesIO()
    buf.write(pdf.output())
    buf.seek(0)

    filename = f"qualityguard_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
    report_path = os.path.join(Config.REPORTS_DIR, filename)
    os.makedirs(Config.REPORTS_DIR, exist_ok=True)
    with open(report_path, "wb") as f:
        f.write(buf.read())
    buf.seek(0)

    return send_file(
        buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )
