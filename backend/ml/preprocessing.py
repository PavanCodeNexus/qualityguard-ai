"""
QualityGuard AI - Data Preprocessing Pipeline
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
import joblib
import os
from pathlib import Path

FEATURE_COLS = [
    "temperature", "pressure", "vibration", "speed",
    "humidity", "power_consumption", "cycle_time", "production_rate",
]
TARGET_COL = "is_defective"


class ManufacturingPreprocessor:
    """Fit-once, transform-many preprocessing pipeline."""

    def __init__(self, models_dir: str = "./models"):
        self.models_dir = Path(models_dir)
        self.scaler = StandardScaler()
        self.imputer = SimpleImputer(strategy="median")
        self.label_encoders: dict = {}
        self.feature_cols = FEATURE_COLS
        self.target_col = TARGET_COL
        self.is_fitted = False

    # ------------------------------------------------------------------
    def fit_transform(self, df: pd.DataFrame):
        """Clean, encode, scale and split the raw dataframe."""
        df = df.copy()

        # Drop rows missing the target
        df = df.dropna(subset=[self.target_col])

        # Numeric features only (categorical handled separately)
        X = df[self.feature_cols].copy()
        y = df[self.target_col].astype(int)

        # Impute then scale
        X_imputed = self.imputer.fit_transform(X)
        X_scaled  = self.scaler.fit_transform(X_imputed)

        self.is_fitted = True
        return train_test_split(X_scaled, y, test_size=0.2,
                                random_state=42, stratify=y)

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        """Transform new data using already fitted scaler/imputer."""
        if not self.is_fitted:
            raise RuntimeError("Preprocessor is not fitted. Call fit_transform first.")
        X = df[self.feature_cols].copy()
        X_imputed = self.imputer.transform(X)
        return self.scaler.transform(X_imputed)

    def transform_single(self, params: dict) -> np.ndarray:
        """Transform a single reading dict into a model-ready array."""
        row = {col: params.get(col, 0.0) for col in self.feature_cols}
        df = pd.DataFrame([row])
        return self.transform(df)

    # ------------------------------------------------------------------
    def save(self, prefix: str = "preprocessor"):
        self.models_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.scaler,  self.models_dir / f"{prefix}_scaler.joblib")
        joblib.dump(self.imputer, self.models_dir / f"{prefix}_imputer.joblib")
        print(f"[Preprocessor] Saved → {self.models_dir}")

    def load(self, prefix: str = "preprocessor"):
        self.scaler  = joblib.load(self.models_dir / f"{prefix}_scaler.joblib")
        self.imputer = joblib.load(self.models_dir / f"{prefix}_imputer.joblib")
        self.is_fitted = True
        print(f"[Preprocessor] Loaded from {self.models_dir}")
