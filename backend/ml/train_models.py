"""
QualityGuard AI - ML Training Entry Point
Run:  python -m backend.ml.train_models
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import numpy as np
from backend.ml.data_generator import generate_dataset, save_dataset
from backend.ml.preprocessing import ManufacturingPreprocessor
from backend.ml.anomaly_detection import AnomalyDetector
from backend.ml.defect_prediction import DefectPredictor
from backend.ml.evaluation import evaluate_classifier, summarise_evaluation
from backend.config import Config


def run_training(dataset_path: str | None = None):
    Config.ensure_directories()
    models_dir = Config.MODELS_DIR
    datasets_dir = Config.DATASETS_DIR

    # -----------------------------------------------------------
    # 1. Load or generate dataset
    # -----------------------------------------------------------
    if dataset_path:
        print(f"[Train] Loading dataset from {dataset_path}")
        df = pd.read_csv(dataset_path)
    else:
        default_path = Path(datasets_dir) / "manufacturing_data.csv"
        if default_path.exists():
            print(f"[Train] Loading existing dataset {default_path}")
            df = pd.read_csv(default_path)
        else:
            print("[Train] Generating synthetic dataset …")
            df = generate_dataset(5000)
            save_dataset(df, str(default_path))

    print(f"[Train] Dataset shape: {df.shape}  Defective: {df['is_defective'].sum()}")

    # -----------------------------------------------------------
    # 2. Preprocessing
    # -----------------------------------------------------------
    preprocessor = ManufacturingPreprocessor(models_dir=models_dir)
    X_train, X_test, y_train, y_test = preprocessor.fit_transform(df)
    preprocessor.save()

    # -----------------------------------------------------------
    # 3. Anomaly detection (trained on majority class = good products)
    # -----------------------------------------------------------
    good_mask = y_train == 0
    X_normal = X_train[good_mask] if hasattr(good_mask, '__iter__') else X_train[good_mask.values]
    detector = AnomalyDetector(models_dir=models_dir, contamination=0.1)
    detector.train(X_normal)
    detector.save()

    # -----------------------------------------------------------
    # 4. Defect prediction classifier
    # -----------------------------------------------------------
    predictor = DefectPredictor(models_dir=models_dir)
    predictor.train(X_train, y_train)
    predictor.save()

    # -----------------------------------------------------------
    # 5. Evaluation
    # -----------------------------------------------------------
    y_pred  = predictor.predict(X_test)
    y_proba = predictor.predict_proba(X_test)[:, 1]
    metrics = evaluate_classifier(y_test, y_pred, y_proba)
    print("\n========== Defect Predictor Evaluation ==========")
    print(summarise_evaluation(metrics))
    print(f"Confusion Matrix:\n{np.array(metrics['confusion_matrix'])}")
    print("=================================================\n")

    return metrics


if __name__ == "__main__":
    dataset_arg = sys.argv[1] if len(sys.argv) > 1 else None
    run_training(dataset_arg)
