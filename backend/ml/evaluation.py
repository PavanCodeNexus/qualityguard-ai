"""
QualityGuard AI - Model Evaluation Utilities
"""
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report,
)
from typing import Dict, Any


def evaluate_classifier(y_true: np.ndarray, y_pred: np.ndarray,
                         y_proba: np.ndarray | None = None) -> Dict[str, Any]:
    """Compute all classification metrics and return as a dict."""
    metrics: Dict[str, Any] = {
        "accuracy":         round(float(accuracy_score(y_true, y_pred)), 4),
        "precision":        round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall":           round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score":         round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
        "classification_report": classification_report(y_true, y_pred, output_dict=True),
    }
    if y_proba is not None:
        try:
            metrics["roc_auc"] = round(float(roc_auc_score(y_true, y_proba)), 4)
        except Exception:
            metrics["roc_auc"] = None
    return metrics


def summarise_evaluation(metrics: Dict[str, Any]) -> str:
    """Return a human-readable summary string."""
    lines = [
        f"Accuracy : {metrics['accuracy']:.4f}",
        f"Precision: {metrics['precision']:.4f}",
        f"Recall   : {metrics['recall']:.4f}",
        f"F1-Score : {metrics['f1_score']:.4f}",
    ]
    if metrics.get("roc_auc") is not None:
        lines.append(f"ROC-AUC  : {metrics['roc_auc']:.4f}")
    return "\n".join(lines)
