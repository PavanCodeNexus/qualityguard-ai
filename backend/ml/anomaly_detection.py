"""
QualityGuard AI - Anomaly Detection using Isolation Forest
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
from pathlib import Path
from typing import List, Dict, Any

FEATURE_COLS = [
    "temperature", "pressure", "vibration", "speed",
    "humidity", "power_consumption", "cycle_time", "production_rate",
]

# Normal operating boundaries for rule-based threshold alerts
NORMAL_RANGES = {
    "temperature":       (55.0, 92.0),
    "pressure":          (1.5,  5.8),
    "vibration":         (0.05, 3.2),
    "speed":             (1050, 1950),
    "humidity":          (22.0, 70.0),
    "power_consumption": (8.0,  32.0),
    "cycle_time":        (6.0,  20.0),
    "production_rate":   (70.0, 135.0),
}


class AnomalyDetector:
    def __init__(self, models_dir: str = "./models", contamination: float = 0.1):
        self.models_dir = Path(models_dir)
        self.contamination = contamination
        self.model: IsolationForest | None = None
        self.feature_cols = FEATURE_COLS
        self.is_trained = False

    # ------------------------------------------------------------------
    def train(self, X: np.ndarray) -> "AnomalyDetector":
        """Train Isolation Forest on normal-range production data."""
        self.model = IsolationForest(
            n_estimators=200,
            contamination=self.contamination,
            max_samples="auto",
            random_state=42,
            n_jobs=-1,
        )
        self.model.fit(X)
        self.is_trained = True
        print(f"[AnomalyDetector] Trained on {X.shape[0]} samples")
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Return -1 (anomaly) or 1 (normal) for each row."""
        if not self.is_trained:
            raise RuntimeError("AnomalyDetector not trained.")
        return self.model.predict(X)

    def score_samples(self, X: np.ndarray) -> np.ndarray:
        """Return anomaly scores (more negative = more anomalous)."""
        return self.model.score_samples(X)

    # ------------------------------------------------------------------
    def detect_from_dict(self, params: dict, preprocessor) -> Dict[str, Any]:
        """
        Run both ML anomaly detection and rule-based threshold checks
        on a single reading dictionary. Returns a structured result.
        """
        # --- Rule-based threshold check ---
        threshold_alerts = []
        for param, (lo, hi) in NORMAL_RANGES.items():
            val = params.get(param)
            if val is None:
                continue
            if val < lo or val > hi:
                severity = _classify_severity(val, lo, hi)
                threshold_alerts.append({
                    "parameter":      param,
                    "actual_value":   val,
                    "expected_range": f"{lo} – {hi}",
                    "severity":       severity,
                })

        # --- ML-based anomaly score ---
        ml_anomaly = False
        anomaly_score = 0.0
        if self.is_trained and preprocessor and preprocessor.is_fitted:
            X = preprocessor.transform_single(params)
            pred = self.predict(X)
            score = float(self.score_samples(X)[0])
            ml_anomaly = pred[0] == -1
            anomaly_score = round(score, 4)

        overall_anomaly = ml_anomaly or len(threshold_alerts) > 0
        return {
            "is_anomaly":        overall_anomaly,
            "ml_anomaly":        ml_anomaly,
            "anomaly_score":     anomaly_score,
            "threshold_alerts":  threshold_alerts,
            "alert_count":       len(threshold_alerts),
        }

    # ------------------------------------------------------------------
    def save(self, name: str = "anomaly_detector"):
        self.models_dir.mkdir(parents=True, exist_ok=True)
        path = self.models_dir / f"{name}.joblib"
        joblib.dump(self.model, path)
        print(f"[AnomalyDetector] Saved → {path}")

    def load(self, name: str = "anomaly_detector"):
        path = self.models_dir / f"{name}.joblib"
        self.model = joblib.load(path)
        self.is_trained = True
        print(f"[AnomalyDetector] Loaded from {path}")


def _classify_severity(val: float, lo: float, hi: float) -> str:
    """Classify deviation severity based on how far outside normal range."""
    mid = (lo + hi) / 2
    half = (hi - lo) / 2
    deviation_ratio = (abs(val - mid) - half) / half
    if deviation_ratio < 0.1:
        return "low"
    elif deviation_ratio < 0.3:
        return "medium"
    elif deviation_ratio < 0.6:
        return "high"
    return "critical"
