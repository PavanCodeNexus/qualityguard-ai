"""
Agent 2: Quality Analysis Agent
Analyses sensor readings against historical baselines and uses Gemini
to explain potential quality problems.
"""
import json
import logging
from typing import Any, Dict, List
from .base_agent import BaseAgent
from backend.services.gemini_client import get_gemini_client

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a manufacturing quality control expert AI.
You analyse sensor data deviations and explain their impact on product quality.
Be specific, technical, and concise. Always reference the actual values provided."""


class QualityAnalysisAgent(BaseAgent):
    def __init__(self):
        super().__init__("QualityAnalysisAgent")

    # ------------------------------------------------------------------
    def analyse(self, sensor_data: List[Dict[str, Any]],
                 monitoring_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyse current sensor readings against normal ranges and generate
        a Gemini-powered quality analysis.
        """
        def _run():
            alerts = monitoring_result.get("alerts", [])
            machine_statuses = monitoring_result.get("machine_statuses", {})

            # Build a compact summary for LLM context
            alert_summary = json.dumps(alerts[:20], indent=2)  # cap at 20 to stay within token limits
            machine_summary = json.dumps(machine_statuses, indent=2)

            prompt = f"""
You are analysing manufacturing process data. Here is the current status:

MACHINE STATUS:
{machine_summary}

ACTIVE ALERTS ({len(alerts)} total, showing up to 20):
{alert_summary}

RAW SENSOR SAMPLE (first machine):
{json.dumps(sensor_data[0] if sensor_data else {{}}, indent=2)}

Tasks:
1. Identify the most critical quality risks from the sensor deviations above.
2. Explain what product defects are likely given these readings.
3. Assess the overall production quality health (Good / At Risk / Critical).
4. Rate the quality health from 0-100.

Respond in this JSON structure:
{{
  "quality_health": "Good|At Risk|Critical",
  "quality_score": <0-100>,
  "top_risks": ["<risk 1>", "<risk 2>", "<risk 3>"],
  "defect_likelihood": "<explanation>",
  "analysis_summary": "<2-3 sentence summary>"
}}
"""
            gemini = get_gemini_client()
            raw = gemini.generate_text(prompt, system_instruction=SYSTEM_PROMPT, temperature=0.2)
            model_used = gemini.active_model

            # Parse JSON from response
            try:
                # Strip markdown code fences if present
                cleaned = raw.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.split("```")[1]
                    if cleaned.startswith("json"):
                        cleaned = cleaned[4:]
                analysis = json.loads(cleaned.strip())
            except Exception:
                analysis = {
                    "quality_health":    "At Risk" if alerts else "Good",
                    "quality_score":     70 if alerts else 90,
                    "top_risks":         [a["description"] for a in alerts[:3]],
                    "defect_likelihood": raw[:500],
                    "analysis_summary":  raw[:200],
                }

            analysis["model_used"] = model_used
            analysis["alert_count"] = len(alerts)
            return analysis

        result, elapsed_ms = self._timed_run(_run)
        self._log_execution("analyse", {"alert_count": monitoring_result.get("total_alerts")},
                            result, "success", elapsed_ms, result.get("model_used"))
        return result
