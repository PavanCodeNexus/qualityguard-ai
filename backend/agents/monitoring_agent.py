"""
Agent 1: Process Monitoring Agent
Collects and validates sensor readings, identifies threshold breaches,
and generates real-time alerts.
"""
import json
import logging
from typing import Any, Dict, List
from .base_agent import BaseAgent
from backend.ml.anomaly_detection import AnomalyDetector, _classify_severity

logger = logging.getLogger(__name__)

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


class ProcessMonitoringAgent(BaseAgent):
    """
    Collects sensor readings, validates against operating ranges,
    and returns structured alerts + a monitoring summary.
    """

    def __init__(self):
        super().__init__("ProcessMonitoringAgent")

    # ------------------------------------------------------------------
    def monitor(self, sensor_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process a list of sensor reading dicts.
        Returns alerts and a per-machine status summary.
        """
        def _run():
            alerts = []
            machine_statuses = {}

            for reading in sensor_data:
                mid = reading.get("machine_id", "UNKNOWN")
                machine_alerts = []

                for param, (lo, hi) in NORMAL_RANGES.items():
                    val = reading.get(param)
                    if val is None:
                        continue
                    if val < lo or val > hi:
                        severity = _classify_severity(val, lo, hi)
                        machine_alerts.append({
                            "machine_id":     mid,
                            "parameter":      param,
                            "actual_value":   round(val, 3),
                            "expected_range": f"{lo} – {hi}",
                            "severity":       severity,
                            "description":    f"{param.replace('_', ' ').title()} "
                                              f"({val:.2f}) is outside normal range "
                                              f"[{lo}, {hi}].",
                        })
                        alerts.append(machine_alerts[-1])

                # Determine overall machine health
                severities = [a["severity"] for a in machine_alerts]
                if "critical" in severities:
                    status = "critical"
                elif "high" in severities:
                    status = "warning"
                elif machine_alerts:
                    status = "caution"
                else:
                    status = "operational"

                machine_statuses[mid] = {
                    "status":      status,
                    "alert_count": len(machine_alerts),
                    "parameters":  {p: reading.get(p) for p in NORMAL_RANGES if reading.get(p) is not None},
                }

            return {
                "total_machines":   len(sensor_data),
                "total_alerts":     len(alerts),
                "critical_count":   sum(1 for a in alerts if a["severity"] == "critical"),
                "high_count":       sum(1 for a in alerts if a["severity"] == "high"),
                "alerts":           alerts,
                "machine_statuses": machine_statuses,
            }

        result, elapsed_ms = self._timed_run(_run)
        self._log_execution("monitor", sensor_data, result, "success", elapsed_ms)
        return result
