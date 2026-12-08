"""
QualityGuard AI - Gemini API Client with model fallback support.
"""
import os
import time
import logging
from typing import Optional
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


class GeminiClient:
    """
    Wraps google-genai SDK with:
    - Automatic model fallback chain
    - Basic retry with exponential backoff
    - Structured generate_text helper
    """

    def __init__(self, api_key: str, model_fallbacks: list[str]):
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set. Add it to your .env file.")
        self.client = genai.Client(api_key=api_key)
        self.model_fallbacks = model_fallbacks
        self._active_model: Optional[str] = None

    def _try_generate(self, model: str, prompt: str,
                       system_instruction: str | None,
                       temperature: float) -> str:
        config = types.GenerateContentConfig(
            temperature=temperature,
            system_instruction=system_instruction or "You are QualityGuard AI, an expert manufacturing quality control assistant.",
        )
        response = self.client.models.generate_content(
            model=model,
            contents=prompt,
            config=config,
        )
        return response.text

    def generate_text(self, prompt: str,
                      system_instruction: str | None = None,
                      temperature: float = 0.3,
                      max_retries: int = 2) -> str:
        """
        Try each model in fallback chain.
        Raises RuntimeError only after all fallbacks are exhausted.
        """
        last_error: Exception | None = None
        for model in self.model_fallbacks:
            for attempt in range(max_retries + 1):
                try:
                    result = self._try_generate(model, prompt,
                                                system_instruction, temperature)
                    self._active_model = model
                    return result
                except Exception as exc:
                    last_error = exc
                    logger.warning(f"Gemini [{model}] attempt {attempt+1} failed: {exc}")
                    if attempt < max_retries:
                        time.sleep(2 ** attempt)
        raise RuntimeError(
            f"All Gemini model fallbacks exhausted. Last error: {last_error}"
        )

    @property
    def active_model(self) -> str | None:
        return self._active_model


_client_instance: GeminiClient | None = None


def get_gemini_client() -> GeminiClient:
    """Return a module-level singleton, initialised on first call."""
    global _client_instance
    if _client_instance is None:
        from backend.config import Config
        _client_instance = GeminiClient(
            api_key=Config.GEMINI_API_KEY,
            model_fallbacks=Config.GEMINI_MODEL_FALLBACKS,
        )
    return _client_instance
