"""
Agent 4: Process Optimization Agent
Analyses defect predictions and quality reports, identifies root causes,
and recommends corrective actions using Gemini.
"""
import json
import logging
from typing import Any, Dict, List
from .base_agent import BaseAgent
from backend.services.gemini_client import get_gemini_client

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a manufacturing process optimization expert.
Your job is to recommend specific, actionable corrective actions based on
sensor readings, defect predictions, and quality analysis results.
Always provide concrete parameter adjustments, not vague advice."""


class ProcessOptimizationAgent(BaseAgent):
    def __init__(self):
        super().__init__("ProcessOptimizationAgent")

    # ------------------------------------------------------------------
    def optimize(self, sensor_data: List[Dict[str, Any]],
                 quality_analysis: Dict[str, Any],
                 prediction_result: Dict[str, Any],
                 rag_context: str = "") -> Dict[str, Any]:
        """
        Generate root cause analysis and corrective recommendations.
        """
        def _run():
            alerts = quality_analysis.get("alerts", [])
            top_risks = quality_analysis.get("top_risks", [])
            risk_level = prediction_result.get("risk_level", "Unknown")
            defect_prob = prediction_result.get("defect_probability", 0.0)
            top_features = dict(list(
                prediction_result.get("feature_importance", {}).items()
            )[:5])

            rag_section = f"\nKNOWLEDGE BASE CONTEXT:\n{rag_context}\n" if rag_context else ""

            prompt = f"""
You are a process optimization AI for a manufacturing plant.

CURRENT SITUATION:
- Defect Probability: {defect_prob:.1%}
- Risk Level: {risk_level}
- Quality Score: {quality_analysis.get('quality_score', 'N/A')}
- Active Alerts: {quality_analysis.get('alert_count', 0)}

TOP QUALITY RISKS:
{json.dumps(top_risks, indent=2)}

MOST IMPORTANT SENSOR DEVIATIONS (by ML feature importance):
{json.dumps(top_features, indent=2)}

CURRENT SENSOR READINGS (first machine):
{json.dumps(sensor_data[0] if sensor_data else {{}}, indent=2)}
{rag_section}
Please provide a comprehensive optimization response in this exact JSON structure:
{{
  "root_causes": [
    {{"cause": "<cause>", "evidence": "<which sensor/parameter supports this>", "confidence": "High|Medium|Low"}}
  ],
  "corrective_actions": [
    {{"action": "<specific action>", "parameter": "<parameter to adjust>", "target_value": "<value or range>", "priority": "Urgent|High|Medium|Low"}}
  ],
  "preventive_maintenance": [
    {{"recommendation": "<maintenance task>", "machine": "<machine id>", "urgency": "Immediate|Within 24h|Within 1 week"}}
  ],
  "parameter_optimizations": [
    {{"parameter": "<name>", "current": "<current value>", "recommended": "<target value>", "reason": "<explanation>"}}
  ],
  "expected_improvement": "<projected defect rate reduction and quality improvement>",
  "summary": "<2-3 sentence executive summary>"
}}
"""
            gemini = get_gemini_client()
            raw = gemini.generate_text(prompt, system_instruction=SYSTEM_PROMPT, temperature=0.2)
            model_used = gemini.active_model

            # Parse JSON
            try:
                cleaned = raw.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("```")[1]
                    if cleaned.startswith("json"):
                        cleaned = cleaned[4:]
                recommendations = json.loads(cleaned.strip())
            except Exception:
                recommendations = {
                    "root_causes":             [{"cause": "Sensor deviation detected", "evidence": str(top_features), "confidence": "Medium"}],
                    "corrective_actions":      [{"action": "Inspect and recalibrate sensors", "parameter": "all", "target_value": "normal range", "priority": "High"}],
                    "preventive_maintenance":  [],
                    "parameter_optimizations": [],
                    "expected_improvement":    "Improvement expected after corrective actions.",
                    "summary":                 raw[:300],
                }

            recommendations["model_used"] = model_used
            return recommendations

        result, elapsed_ms = self._timed_run(_run)
        self._log_execution("optimize",
                            {"risk_level": prediction_result.get("risk_level")},
                            result, "success", elapsed_ms, result.get("model_used"))
        return result
