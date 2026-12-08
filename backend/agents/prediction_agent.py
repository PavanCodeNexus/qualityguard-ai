"""
Agent 3: Defect Prediction Agent
Uses trained ML models to calculate defect probabilities and generates
Gemini-powered explanations for each prediction.
"""
import json
import logging
from typing import Any, Dict, List
from pathlib import Path
from .base_agent import BaseAgent
from backend.ml.defect_prediction import DefectPredictor
from backend.ml.anomaly_detection import AnomalyDetector
from backend.ml.preprocessing import ManufacturingPreprocessor
from backend.services.gemini_client import get_gemini_client
from backend.config import Config

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a defect prediction specialist for manufacturing quality control.
Explain ML predictions in plain English, mentioning which parameters most contributed
to the prediction. Be concise and actionable."""


class DefectPredictionAgent(BaseAgent):
    def __init__(self):
        super().__init__("DefectPredictionAgent")
        self._preprocessor: ManufacturingPreprocessor | None = None
        self._predictor: DefectPredictor | None = None
        self._detector: AnomalyDetector | None = None
        self._models_loaded = False

    def _ensure_models(self):
        if self._models_loaded:
            return
        models_dir = Config.MODELS_DIR
        try:
            self._preprocessor = ManufacturingPreprocessor(models_dir=models_dir)
            self._preprocessor.load()
            self._predictor = DefectPredictor(models_dir=models_dir)
            self._predictor.load()
            self._detector = AnomalyDetector(models_dir=models_dir)
            self._detector.load()
            self._models_loaded = True
            logger.info("[DefectPredictionAgent] Models loaded successfully")
        except Exception as e:
            logger.warning(f"[DefectPredictionAgent] Models not loaded: {e}. "
                           "Run train_models first.")

    # ------------------------------------------------------------------
    def predict(self, sensor_params: Dict[str, Any]) -> Dict[str, Any]:
        """Run ML prediction + anomaly detection + Gemini explanation."""
        self._ensure_models()

        def _run():
            result: Dict[str, Any] = {
                "defect_probability": 0.0,
                "risk_level":         "Unknown",
                "confidence_score":   0.0,
                "feature_importance": {},
                "anomaly_result":     {},
                "explanation":        "",
                "models_available":   self._models_loaded,
            }

            # --- ML prediction ---
            if self._models_loaded:
                pred = self._predictor.predict_single(sensor_params, self._preprocessor)
                result.update(pred)
                anom = self._detector.detect_from_dict(sensor_params, self._preprocessor)
                result["anomaly_result"] = anom
            else:
                # Fallback: rule-based heuristic (no ML)
                from backend.ml.anomaly_detection import AnomalyDetector
                anom = AnomalyDetector()
                anom_result = anom.detect_from_dict(sensor_params, None)
                result["anomaly_result"] = anom_result
                alert_count = anom_result.get("alert_count", 0)
                result["defect_probability"] = min(0.9, alert_count * 0.15)
                result["risk_level"] = (
                    "Critical" if alert_count >= 4 else
                    "Warning"  if alert_count >= 2 else
                    "Normal"
                )
                result["confidence_score"] = 0.5

            # --- Gemini explanation ---
            top_features = dict(list(result["feature_importance"].items())[:5]) \
                           if result["feature_importance"] else {}

            prompt = f"""
Manufacturing defect prediction result:

Sensor Parameters:
{json.dumps(sensor_params, indent=2)}

ML Prediction:
- Defect Probability: {result['defect_probability']:.1%}
- Risk Level: {result['risk_level']}
- Confidence: {result['confidence_score']:.1%}
- Top Contributing Features: {json.dumps(top_features, indent=2)}

Anomaly Detection:
- Anomalies Detected: {result['anomaly_result'].get('is_anomaly', False)}
- Threshold Alerts: {len(result['anomaly_result'].get('threshold_alerts', []))}

Provide a 3-5 sentence explanation of:
1. Why this prediction was made (reference actual sensor values)
2. Which parameters are most problematic
3. What type of defects might occur
Keep it concise and actionable for a production engineer.
"""
            try:
                gemini = get_gemini_client()
                result["explanation"] = gemini.generate_text(
                    prompt, system_instruction=SYSTEM_PROMPT, temperature=0.3)
                result["model_used"] = gemini.active_model
            except Exception as exc:
                result["explanation"] = (
                    f"ML prediction: {result['defect_probability']:.1%} defect probability "
                    f"({result['risk_level']} risk). Gemini explanation unavailable: {exc}"
                )
            return result

        result, elapsed_ms = self._timed_run(_run)
        self._log_execution("predict", sensor_params, result, "success", elapsed_ms,
                            result.get("model_used"))
        return result
