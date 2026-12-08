"""
QualityGuard AI - Defect Prediction ML Model (Random Forest)
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV
import joblib
from pathlib import Path
from typing import Dict, Any, Tuple

FEATURE_COLS = [
    "temperature", "pressure", "vibration", "speed",
    "humidity", "power_consumption", "cycle_time", "production_rate",
]

RISK_THRESHOLDS = {
    "Normal":   (0.00, 0.35),
    "Warning":  (0.35, 0.65),
    "Critical": (0.65, 1.00),
}


def classify_risk(probability: float) -> str:
    for level, (lo, hi) in RISK_THRESHOLDS.items():
        if lo <= probability <= hi:
            return level
    return "Critical"


class DefectPredictor:
    def __init__(self, models_dir: str = "./models"):
        self.models_dir = Path(models_dir)
        self.model: RandomForestClassifier | None = None
        self.feature_cols = FEATURE_COLS
        self.feature_importances_: np.ndarray | None = None
        self.model_version = "1.0.0"
        self.is_trained = False

    # ------------------------------------------------------------------
    def train(self, X_train: np.ndarray, y_train: np.ndarray) -> "DefectPredictor":
        rf = RandomForestClassifier(
            n_estimators=200,
            max_depth=12,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        )
        # Only calibrate if both classes are present
        unique_classes = np.unique(y_train)
        if len(unique_classes) >= 2:
            self.model = CalibratedClassifierCV(rf, cv=3, method="isotonic")
        else:
            self.model = rf
        self.model.fit(X_train, y_train)

        # Extract feature importances from the base estimator
        base_rf = (self.model.calibrated_classifiers_[0].estimator
                   if hasattr(self.model, "calibrated_classifiers_") else self.model)
        self.feature_importances_ = base_rf.feature_importances_
        self.is_trained = True
        print(f"[DefectPredictor] Trained on {X_train.shape[0]} samples")
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if not self.is_trained:
            raise RuntimeError("DefectPredictor not trained.")
        return self.model.predict_proba(X)

    def predict(self, X: np.ndarray) -> np.ndarray:
        probas = self.predict_proba(X)
        return (probas[:, 1] >= 0.35).astype(int)

    # ------------------------------------------------------------------
    def predict_single(self, params: dict, preprocessor) -> Dict[str, Any]:
        """Full prediction pipeline for a single reading dictionary."""
        X = preprocessor.transform_single(params)
        proba = self.predict_proba(X)[0]
        defect_prob = float(proba[1])
        risk_level  = classify_risk(defect_prob)

        # Feature importance for this prediction
        importance = {}
        if self.feature_importances_ is not None:
            for feat, imp in zip(self.feature_cols, self.feature_importances_):
                importance[feat] = round(float(imp), 4)
            importance = dict(sorted(importance.items(),
                                     key=lambda x: x[1], reverse=True))

        return {
            "defect_probability": round(defect_prob, 4),
            "risk_level":         risk_level,
            "confidence_score":   round(float(max(proba)), 4),
            "feature_importance": importance,
            "model_version":      self.model_version,
        }

    # ------------------------------------------------------------------
    def save(self, name: str = "defect_predictor"):
        self.models_dir.mkdir(parents=True, exist_ok=True)
        path = self.models_dir / f"{name}.joblib"
        joblib.dump({"model": self.model,
                     "feature_importances": self.feature_importances_,
                     "model_version": self.model_version}, path)
        print(f"[DefectPredictor] Saved → {path}")

    def load(self, name: str = "defect_predictor"):
        path = self.models_dir / f"{name}.joblib"
        data = joblib.load(path)
        self.model = data["model"]
        self.feature_importances_ = data.get("feature_importances")
        self.model_version = data.get("model_version", "1.0.0")
        self.is_trained = True
        print(f"[DefectPredictor] Loaded from {path}")
