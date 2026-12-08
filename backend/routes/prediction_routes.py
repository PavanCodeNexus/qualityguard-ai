"""
Flask API Routes - Prediction and Anomaly Detection endpoints
"""
import json
import numpy as np
from datetime import datetime
from flask import Blueprint, request, jsonify
from backend.models import db, DefectPrediction, AnomalyAlert, Machine, AIRecommendation
from backend.agents.orchestrator import AgentOrchestrator
from backend.agents.prediction_agent import DefectPredictionAgent
from backend.ml.anomaly_detection import AnomalyDetector
from backend.ml.preprocessing import ManufacturingPreprocessor
from backend.config import Config

class _NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, (np.bool_,)):
            return bool(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super().default(obj)


def _safe_jsonify(data):
    """jsonify-compatible that handles numpy types."""
    from flask import current_app, Response
    return Response(
        json.dumps(data, cls=_NumpyEncoder),
        status=200,
        mimetype="application/json",
    )


prediction_bp = Blueprint("prediction", __name__)
_orchestrator = None
_pred_agent = None


def _get_orchestrator() -> AgentOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AgentOrchestrator()
    return _orchestrator


def _get_pred_agent() -> DefectPredictionAgent:
    global _pred_agent
    if _pred_agent is None:
        _pred_agent = DefectPredictionAgent()
    return _pred_agent


@prediction_bp.route("/api/predictions", methods=["POST"])
def run_prediction():
    """
    POST body: { sensor_params: {...}, machine_id: "M001", batch_id: null }
    """
    data = request.get_json(force=True)
    sensor_params = data.get("sensor_params", {})
    machine_id    = data.get("machine_id", "M001")
    batch_id_str  = data.get("batch_id")

    if not sensor_params:
        return jsonify({"error": "sensor_params is required"}), 400

    required = ["temperature", "pressure", "vibration", "speed",
                "humidity", "power_consumption", "cycle_time", "production_rate"]
    missing = [f for f in required if f not in sensor_params]
    if missing:
        return jsonify({"error": f"Missing sensor parameters: {missing}"}), 400

    agent = _get_pred_agent()
    result = agent.predict(sensor_params)

    # Persist to DB
    machine = Machine.query.filter_by(machine_id=machine_id).first()
    pred = DefectPrediction(
        machine_id          = machine.id if machine else None,
        defect_probability  = result["defect_probability"],
        risk_level          = result["risk_level"],
        confidence_score    = result["confidence_score"],
        feature_importance  = json.dumps(result.get("feature_importance", {})),
        model_version       = result.get("model_version", "1.0.0"),
        input_parameters    = json.dumps(sensor_params),
        explanation         = result.get("explanation", ""),
    )
    db.session.add(pred)
    db.session.commit()
    result["prediction_id"] = pred.id
    return _safe_jsonify(result)


@prediction_bp.route("/api/anomalies/detect", methods=["POST"])
def detect_anomalies():
    """
    POST body: { readings: [{sensor reading dict}, ...] }
    """
    data = request.get_json(force=True)
    readings = data.get("readings", [])
    if not readings:
        return jsonify({"error": "readings list is required"}), 400

    orchestrator = _get_orchestrator()
    result = orchestrator.run_monitoring_only(readings)

    # Persist critical alerts to DB
    for alert in result.get("alerts", []):
        if alert.get("severity") in ("high", "critical"):
            machine = Machine.query.filter_by(machine_id=alert.get("machine_id")).first()
            db_alert = AnomalyAlert(
                machine_id    = machine.id if machine else None,
                alert_type    = "threshold_breach",
                severity      = alert["severity"],
                parameter     = alert["parameter"],
                actual_value  = alert["actual_value"],
                expected_range= alert["expected_range"],
                description   = alert["description"],
            )
            db.session.add(db_alert)
    db.session.commit()
    return _safe_jsonify(result)


@prediction_bp.route("/api/agents/run", methods=["POST"])
def run_agents():
    """
    Run the full 4-agent pipeline.
    POST body: { sensor_data: [...], batch_id: "...", rag_query: "..." }
    """
    data = request.get_json(force=True)
    sensor_data = data.get("sensor_data", [])
    batch_id    = data.get("batch_id")
    rag_context = data.get("rag_context", "")

    if not sensor_data:
        # Use simulated data if none provided
        from backend.services.sensor_service import generate_latest_readings
        sensor_data = generate_latest_readings()

    orchestrator = _get_orchestrator()
    report = orchestrator.run_full_pipeline(sensor_data, rag_context, batch_id)

    # Persist recommendation to DB if available
    final = report.get("final_report", {})
    if final.get("corrective_actions"):
        actions_json = json.dumps(final.get("corrective_actions", []))
        reco = AIRecommendation(
            recommendation_type = "corrective",
            priority            = "high" if final.get("risk_level") == "Critical" else "medium",
            title               = f"Pipeline Recommendation – {report['timestamp'][:10]}",
            description         = final.get("executive_summary", ""),
            root_cause          = json.dumps(final.get("root_causes", [])),
            corrective_actions  = actions_json,
            expected_improvement = final.get("expected_improvement", ""),
        )
        db.session.add(reco)
        db.session.commit()
        report["recommendation_id"] = reco.id

    return jsonify(report)
