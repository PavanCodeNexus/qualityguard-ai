"""
QualityGuard AI - Base Agent Class
"""
import time
import json
import logging
from typing import Any, Dict
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseAgent:
    """Shared functionality for all QualityGuard agents."""

    def __init__(self, name: str):
        self.name = name
        self.last_execution: Dict[str, Any] | None = None

    def _log_execution(self, task_type: str, input_data: Any,
                       output_data: Any, status: str,
                       elapsed_ms: int, model_used: str | None = None,
                       error: str | None = None) -> Dict[str, Any]:
        record = {
            "agent_name":       self.name,
            "task_type":        task_type,
            "input_data":       json.dumps(input_data, default=str)[:4000],
            "output_data":      json.dumps(output_data, default=str)[:8000],
            "status":           status,
            "error_message":    error,
            "execution_time_ms": elapsed_ms,
            "model_used":       model_used,
            "timestamp":        datetime.utcnow().isoformat(),
        }
        self.last_execution = record
        if status == "error":
            logger.error(f"[{self.name}] {task_type} FAILED: {error}")
        else:
            logger.info(f"[{self.name}] {task_type} OK in {elapsed_ms}ms")
        return record

    def _timed_run(self, func, *args, **kwargs):
        t0 = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        return result, elapsed_ms
