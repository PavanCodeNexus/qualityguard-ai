"""
QualityGuard AI - Agent Orchestrator
Coordinates all 4 agents in sequence:
Production Data → Monitoring → Quality Analysis → Defect Prediction → Optimization → Report
"""
import json
import logging
import time
from typing import Any, Dict, List
from datetime import datetime
from .monitoring_agent import ProcessMonitoringAgent
from .quality_agent import QualityAnalysisAgent
from .prediction_agent import DefectPredictionAgent
from .optimization_agent import ProcessOptimizationAgent

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Central orchestrator that runs the full 4-agent pipeline
    and assembles a final quality report.
    """

    def __init__(self):
        self.monitoring_agent   = ProcessMonitoringAgent()
        self.quality_agent      = QualityAnalysisAgent()
        self.prediction_agent   = DefectPredictionAgent()
        self.optimization_agent = ProcessOptimizationAgent()

    # ------------------------------------------------------------------
    def run_full_pipeline(self,
                           sensor_data: List[Dict[str, Any]],
                           rag_context: str = "",
                           batch_id: str | None = None) -> Dict[str, Any]:
        """
        Execute the complete agent pipeline and return a consolidated report.
        sensor_data: list of sensor reading dicts (one per machine or reading).
        """
        pipeline_start = time.perf_counter()
        report: Dict[str, Any] = {
            "pipeline_id":   f"pipe_{int(time.time())}",
            "batch_id":      batch_id,
            "timestamp":     datetime.utcnow().isoformat(),
            "sensor_count":  len(sensor_data),
            "stages":        {},
            "final_report":  {},
            "execution_ms":  0,
        }

        try:
            # -----------------------------------------------------------
            # Stage 1: Process Monitoring
            # -----------------------------------------------------------
            logger.info("[Orchestrator] Stage 1: Process Monitoring")
            monitoring_result = self.monitoring_agent.monitor(sensor_data)
            report["stages"]["monitoring"] = {
                "status":       "success",
                "total_alerts": monitoring_result["total_alerts"],
                "critical":     monitoring_result["critical_count"],
            }

            # -----------------------------------------------------------
            # Stage 2: Quality Analysis
            # -----------------------------------------------------------
            logger.info("[Orchestrator] Stage 2: Quality Analysis")
            quality_result = self.quality_agent.analyse(sensor_data, monitoring_result)
            # Merge alerts into quality result for downstream agents
            quality_result["alerts"] = monitoring_result.get("alerts", [])
            report["stages"]["quality_analysis"] = {
                "status":        "success",
                "quality_health": quality_result.get("quality_health"),
                "quality_score":  quality_result.get("quality_score"),
            }

            # -----------------------------------------------------------
            # Stage 3: Defect Prediction (use first / most critical reading)
            # -----------------------------------------------------------
            logger.info("[Orchestrator] Stage 3: Defect Prediction")
            # Pick the most stressed machine for prediction
            primary_reading = _pick_primary_reading(sensor_data, monitoring_result)
            prediction_result = self.prediction_agent.predict(primary_reading)
            report["stages"]["defect_prediction"] = {
                "status":             "success",
                "defect_probability": prediction_result.get("defect_probability"),
                "risk_level":         prediction_result.get("risk_level"),
            }

            # -----------------------------------------------------------
            # Stage 4: Process Optimization
            # -----------------------------------------------------------
            logger.info("[Orchestrator] Stage 4: Process Optimization")
            optimization_result = self.optimization_agent.optimize(
                sensor_data, quality_result, prediction_result, rag_context
            )
            report["stages"]["optimization"] = {
                "status":           "success",
                "root_causes":      len(optimization_result.get("root_causes", [])),
                "actions":          len(optimization_result.get("corrective_actions", [])),
            }

            # -----------------------------------------------------------
            # Assemble final report
            # -----------------------------------------------------------
            report["final_report"] = {
                "quality_health":        quality_result.get("quality_health", "Unknown"),
                "quality_score":         quality_result.get("quality_score", 0),
                "defect_probability":    prediction_result.get("defect_probability", 0),
                "risk_level":            prediction_result.get("risk_level", "Unknown"),
                "active_alerts":         monitoring_result.get("total_alerts", 0),
                "critical_alerts":       monitoring_result.get("critical_count", 0),
                "top_risks":             quality_result.get("top_risks", []),
                "analysis_summary":      quality_result.get("analysis_summary", ""),
                "prediction_explanation": prediction_result.get("explanation", ""),
                "root_causes":           optimization_result.get("root_causes", []),
                "corrective_actions":    optimization_result.get("corrective_actions", []),
                "preventive_maintenance": optimization_result.get("preventive_maintenance", []),
                "parameter_optimizations": optimization_result.get("parameter_optimizations", []),
                "expected_improvement":  optimization_result.get("expected_improvement", ""),
                "executive_summary":     optimization_result.get("summary", ""),
                "machine_statuses":      monitoring_result.get("machine_statuses", {}),
            }

        except Exception as exc:
            logger.error(f"[Orchestrator] Pipeline failed: {exc}", exc_info=True)
            report["error"] = str(exc)

        report["execution_ms"] = int((time.perf_counter() - pipeline_start) * 1000)
        logger.info(f"[Orchestrator] Pipeline complete in {report['execution_ms']}ms")
        return report

    # ------------------------------------------------------------------
    def run_prediction_only(self, sensor_params: Dict[str, Any]) -> Dict[str, Any]:
        """Quick prediction for a single sensor reading dict."""
        return self.prediction_agent.predict(sensor_params)

    def run_monitoring_only(self, sensor_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        return self.monitoring_agent.monitor(sensor_data)


def _pick_primary_reading(sensor_data: List[Dict[str, Any]],
                           monitoring_result: Dict[str, Any]) -> Dict[str, Any]:
    """Pick the sensor reading from the machine with the most alerts."""
    if not sensor_data:
        return {}
    machine_statuses = monitoring_result.get("machine_statuses", {})
    best_mid = max(machine_statuses, key=lambda m: machine_statuses[m].get("alert_count", 0),
                   default=None)
    if best_mid:
        for r in sensor_data:
            if r.get("machine_id") == best_mid:
                return r
    return sensor_data[0]
