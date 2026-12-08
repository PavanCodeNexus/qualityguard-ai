"""
Flask API Routes - Dashboard summary and health endpoints
"""
import json
from datetime import datetime, timedelta
from flask import Blueprint, jsonify
from backend.models import (
    db, Machine, ProductionBatch, SensorReading,
    DefectPrediction, AnomalyAlert, AIRecommendation,
)
from backend.services.sensor_service import generate_latest_readings, generate_time_series

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat(),
                    "service": "QualityGuard AI"})


@dashboard_bp.route("/api/dashboard/summary", methods=["GET"])
def dashboard_summary():
    # Aggregate stats from DB
    total_batches  = ProductionBatch.query.count()
    total_units    = db.session.query(db.func.sum(ProductionBatch.total_units)).scalar() or 0
    good_units     = db.session.query(db.func.sum(ProductionBatch.good_units)).scalar() or 0
    defective_units = db.session.query(db.func.sum(ProductionBatch.defective_units)).scalar() or 0
    defect_rate    = (defective_units / total_units * 100) if total_units > 0 else 0.0
    avg_quality    = db.session.query(db.func.avg(ProductionBatch.quality_score)).scalar() or 95.0

    active_alerts  = AnomalyAlert.query.filter_by(is_resolved=False).count()
    machines       = Machine.query.all()
    machine_summary = {
        "total":       len(machines),
        "operational": sum(1 for m in machines if m.status == "operational"),
        "warning":     sum(1 for m in machines if m.status == "warning"),
        "critical":    sum(1 for m in machines if m.status == "critical"),
        "offline":     sum(1 for m in machines if m.status == "offline"),
    }

    # Recent defect predictions
    recent_preds = DefectPrediction.query.order_by(
        DefectPrediction.timestamp.desc()).limit(5).all()

    return jsonify({
        "production": {
            "total_batches":    total_batches,
            "total_units":      int(total_units),
            "good_units":       int(good_units),
            "defective_units":  int(defective_units),
            "defect_rate":      round(defect_rate, 2),
            "avg_quality_score": round(float(avg_quality), 2),
        },
        "alerts": {
            "active": active_alerts,
        },
        "machines": machine_summary,
        "recent_predictions": [p.to_dict() for p in recent_preds],
        "timestamp": datetime.utcnow().isoformat(),
    })


@dashboard_bp.route("/api/machines", methods=["GET"])
def get_machines():
    machines = Machine.query.all()
    return jsonify([m.to_dict() for m in machines])


@dashboard_bp.route("/api/production", methods=["GET"])
def get_production():
    batches = ProductionBatch.query.order_by(
        ProductionBatch.created_at.desc()).limit(50).all()
    return jsonify([b.to_dict() for b in batches])


@dashboard_bp.route("/api/sensors/latest", methods=["GET"])
def get_latest_sensors():
    """Return latest simulated sensor readings + recent DB readings."""
    simulated = generate_latest_readings()
    # Also fetch last 10 DB readings
    db_readings = SensorReading.query.order_by(
        SensorReading.timestamp.desc()).limit(10).all()
    return jsonify({
        "simulated": simulated,
        "historical": [r.to_dict() for r in db_readings],
        "note": "Simulated data is clearly labelled. Architecture is IoT-ready.",
    })


@dashboard_bp.route("/api/sensors/timeseries/<machine_id>", methods=["GET"])
def get_sensor_timeseries(machine_id: str):
    series = generate_time_series(machine_id, hours=24, interval_minutes=5)
    return jsonify({"machine_id": machine_id, "series": series})


@dashboard_bp.route("/api/quality/analytics", methods=["GET"])
def get_quality_analytics():
    # Defect distribution
    batches = ProductionBatch.query.order_by(ProductionBatch.created_at.desc()).limit(30).all()

    defect_data = [
        {"batch_id": b.batch_id, "defect_rate": b.defect_rate,
         "quality_score": b.quality_score, "date": b.created_at.isoformat()}
        for b in batches
    ]

    # Machine-wise defect analysis
    machine_defects = db.session.query(
        Machine.machine_id, Machine.name,
        db.func.avg(ProductionBatch.defect_rate).label("avg_defect_rate"),
        db.func.count(ProductionBatch.id).label("batch_count"),
    ).join(ProductionBatch, Machine.id == ProductionBatch.machine_id, isouter=True
    ).group_by(Machine.id).all()

    machine_analytics = [
        {"machine_id": r.machine_id, "name": r.name,
         "avg_defect_rate": round(float(r.avg_defect_rate or 0), 2),
         "batch_count": r.batch_count}
        for r in machine_defects
    ]

    # Prediction risk distribution
    risk_counts = db.session.query(
        DefectPrediction.risk_level,
        db.func.count(DefectPrediction.id).label("count"),
    ).group_by(DefectPrediction.risk_level).all()

    return jsonify({
        "defect_trend":       defect_data,
        "machine_analytics":  machine_analytics,
        "risk_distribution":  [{"risk_level": r.risk_level, "count": r.count}
                               for r in risk_counts],
        "timestamp": datetime.utcnow().isoformat(),
    })


@dashboard_bp.route("/api/alerts", methods=["GET"])
def get_alerts():
    alerts = AnomalyAlert.query.filter_by(is_resolved=False).order_by(
        AnomalyAlert.timestamp.desc()).limit(20).all()
    return jsonify([a.to_dict() for a in alerts])
