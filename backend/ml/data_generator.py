"""
QualityGuard AI - Synthetic Manufacturing Dataset Generator
Generates realistic sensor + defect data for model training.
"""
import numpy as np
import pandas as pd
from pathlib import Path
import os

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

# Normal operating ranges per parameter
NORMAL_RANGES = {
    "temperature":       (60.0, 85.0),
    "pressure":          (2.0,  5.0),
    "vibration":         (0.1,  2.5),
    "speed":             (1200, 1800),
    "humidity":          (30.0, 60.0),
    "power_consumption": (10.0, 25.0),
    "cycle_time":        (8.0,  15.0),
    "production_rate":   (90.0, 120.0),
}

# Defect thresholds — values outside these ranges increase defect probability
DEFECT_THRESHOLDS = {
    "temperature":       (55.0, 92.0),
    "pressure":          (1.5,  5.8),
    "vibration":         (0.05, 3.2),
    "speed":             (1050, 1950),
    "humidity":          (22.0, 70.0),
    "power_consumption": (8.0,  32.0),
    "cycle_time":        (6.0,  20.0),
    "production_rate":   (70.0, 135.0),
}


def _deviation_score(value: float, low: float, high: float) -> float:
    """Return normalised deviation: 0 = inside range, 1 = heavily outside."""
    mid = (low + high) / 2
    half = (high - low) / 2
    return max(0.0, (abs(value - mid) - half) / half)


def generate_dataset(n_samples: int = 5000) -> pd.DataFrame:
    """
    Generate n_samples rows of manufacturing sensor data with realistic
    defect labels derived from physics-based rules (not random labels).
    """
    rows = []
    machine_ids = [f"M{i:03d}" for i in range(1, 6)]
    product_types = ["ProductA", "ProductB", "ProductC"]

    for i in range(n_samples):
        machine_id = np.random.choice(machine_ids)
        product_type = np.random.choice(product_types)

        # Randomly introduce operating anomalies in ~35 % of samples
        anomaly = np.random.random() < 0.35

        def _sample(param):
            lo, hi = NORMAL_RANGES[param]
            val = np.random.uniform(lo, hi)
            if anomaly:
                # Shift value well outside normal range
                direction = np.random.choice([-1, 1])
                shift = np.random.uniform(0.25, 0.60) * (hi - lo)
                val += direction * shift
            return round(float(val), 3)

        temp    = _sample("temperature")
        pres    = _sample("pressure")
        vib     = _sample("vibration")
        spd     = _sample("speed")
        hum     = _sample("humidity")
        power   = _sample("power_consumption")
        cycle   = _sample("cycle_time")
        prod_rt = _sample("production_rate")

        # Compute defect probability from physics-based deviations
        dev_scores = []
        for val, param in [
            (temp,    "temperature"),
            (pres,    "pressure"),
            (vib,     "vibration"),
            (spd,     "speed"),
            (hum,     "humidity"),
            (power,   "power_consumption"),
            (cycle,   "cycle_time"),
            (prod_rt, "production_rate"),
        ]:
            lo, hi = DEFECT_THRESHOLDS[param]
            dev_scores.append(_deviation_score(val, lo, hi))

        # Weighted combination: vibration and temperature most critical
        weights = [0.20, 0.15, 0.25, 0.10, 0.10, 0.08, 0.07, 0.05]
        defect_prob = float(np.dot(dev_scores, weights))
        # Anomaly boost ensures anomalous samples register as defective
        defect_prob = min(1.0, defect_prob + np.random.normal(0, 0.04) + (0.35 if anomaly else 0.0))
        defect_prob = max(0.0, defect_prob)

        is_defective = int(defect_prob > 0.25)

        rows.append({
            "machine_id":        machine_id,
            "product_type":      product_type,
            "temperature":       temp,
            "pressure":          pres,
            "vibration":         vib,
            "speed":             spd,
            "humidity":          hum,
            "power_consumption": power,
            "cycle_time":        cycle,
            "production_rate":   prod_rt,
            "defect_probability": round(defect_prob, 4),
            "is_defective":      is_defective,
        })

    df = pd.DataFrame(rows)
    return df


def save_dataset(df: pd.DataFrame, path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"[DataGen] Saved {len(df)} rows to {path}")


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[2]
    out_path = base / "data" / "datasets" / "manufacturing_data.csv"
    df = generate_dataset(5000)
    save_dataset(df, str(out_path))
    print(df.describe())
    print(f"Defective: {df['is_defective'].sum()} / {len(df)}")
