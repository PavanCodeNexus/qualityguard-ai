"""
QualityGuard AI - Simulated Sensor Data Service
Provides realistic sensor readings for dashboard without requiring real IoT hardware.
All readings are clearly labelled as simulated.
"""
import numpy as np
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

MACHINE_PROFILES = {
    "M001": {"name": "CNC Milling Machine",   "type": "CNC",         "base_temp": 72, "base_pressure": 3.5},
    "M002": {"name": "Hydraulic Press",        "type": "Press",       "base_temp": 65, "base_pressure": 4.2},
    "M003": {"name": "Conveyor System",        "type": "Conveyor",    "base_temp": 55, "base_pressure": 2.1},
    "M004": {"name": "Injection Molder",       "type": "Molder",      "base_temp": 85, "base_pressure": 5.0},
    "M005": {"name": "Assembly Robot",         "type": "Robot",       "base_temp": 48, "base_pressure": 2.8},
}


def _add_noise(val: float, noise_pct: float = 0.03) -> float:
    """Add Gaussian noise relative to value."""
    return val * (1 + np.random.normal(0, noise_pct))


def generate_sensor_reading(machine_id: str = "M001",
                             stress_level: float = 0.0) -> Dict[str, Any]:
    """
    Generate one realistic sensor reading.
    stress_level: 0.0 = normal, 1.0 = maximum stress / near-failure.
    """
    profile = MACHINE_PROFILES.get(machine_id, MACHINE_PROFILES["M001"])
    s = max(0.0, min(1.0, stress_level))

    temp        = _add_noise(profile["base_temp"] + s * 20)
    pressure    = _add_noise(profile["base_pressure"] + s * 1.5)
    vibration   = _add_noise(0.5 + s * 3.0)
    speed       = _add_noise(1500 - s * 400)
    humidity    = _add_noise(45 + s * 20)
    power       = _add_noise(15 + s * 15)
    cycle_time  = _add_noise(10 + s * 8)
    prod_rate   = _add_noise(110 - s * 40)

    return {
        "machine_id":        machine_id,
        "machine_name":      profile["name"],
        "temperature":       round(temp, 2),
        "pressure":          round(pressure, 2),
        "vibration":         round(vibration, 3),
        "speed":             round(speed, 1),
        "humidity":          round(humidity, 2),
        "power_consumption": round(power, 2),
        "cycle_time":        round(cycle_time, 2),
        "production_rate":   round(prod_rate, 2),
        "timestamp":         datetime.utcnow().isoformat(),
        "is_simulated":      True,
    }


def generate_latest_readings() -> List[Dict[str, Any]]:
    """Return one reading per machine (varying stress levels)."""
    readings = []
    for mid in MACHINE_PROFILES:
        stress = random.uniform(0.0, 0.4)  # Mostly normal with occasional variation
        readings.append(generate_sensor_reading(mid, stress))
    return readings


def generate_time_series(machine_id: str = "M001",
                          hours: int = 24,
                          interval_minutes: int = 5) -> List[Dict[str, Any]]:
    """Generate a historical time series for charting."""
    series = []
    now = datetime.utcnow()
    steps = (hours * 60) // interval_minutes
    for i in range(steps):
        ts = now - timedelta(minutes=(steps - i) * interval_minutes)
        # Gradually increase stress in last 2 hours to simulate drift
        stress = 0.05 if i < steps - 24 else 0.05 + (i - (steps - 24)) * 0.02
        reading = generate_sensor_reading(machine_id, min(0.6, stress))
        reading["timestamp"] = ts.isoformat()
        series.append(reading)
    return series
