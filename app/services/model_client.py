"""Local model client for OpenAI-compatible API calls.

Supports any OpenAI-compatible API (e.g., Qwen, LLama.cpp, vLLM, Ollama).
All parameters (base URL, model name, timeout, API key) are configurable.
"""

import time
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import httpx
from app.config import settings
from app.utils.logger import logger


class ModelClientError(Exception):
    """Custom exception for model client errors."""
    pass


class ModelClient:
    """Client for calling OpenAI-compatible local language models."""

    def __init__(self):
        self.base_url = settings.MODEL_BASE_URL.rstrip("/")
        self.model_name = settings.MODEL_NAME
        self.api_key = settings.MODEL_API_KEY
        self.timeout = settings.MODEL_TIMEOUT
        self.max_tokens = settings.MAX_CONTEXT_TOKENS

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.HTTPStatusError)),
    )
    def chat_completion(
        self,
        messages: list,
        temperature: float = 0.3,
        max_tokens: int = None,
    ) -> dict:
        """Call the chat completion API with retry logic.

        Args:
            messages: List of message dicts with 'role' and 'content'.
            temperature: Sampling temperature (lower = more deterministic).
            max_tokens: Max tokens for response. Defaults to 1/4 of context.

        Returns:
            Dict with 'content', 'prompt_tokens', 'completion_tokens'.

        Raises:
            ModelClientError: If all retries fail.
        """
        if max_tokens is None:
            max_tokens = min(2048, self.max_tokens // 4)

        url = f"{self.base_url}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        start_time = time.time()

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                result = response.json()

            duration_ms = int((time.time() - start_time) * 1000)

            choice = result["choices"][0]
            content = choice["message"]["content"]

            usage = result.get("usage", {})
            prompt_tokens = usage.get("prompt_tokens", 0)
            completion_tokens = usage.get("completion_tokens", 0)

            logger.info("Model call completed", extra={
                "model": self.model_name,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "duration_ms": duration_ms,
            })

            return {
                "content": content,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "duration_ms": duration_ms,
            }

        except httpx.TimeoutException as e:
            duration_ms = int((time.time() - start_time) * 1000)
            logger.error("Model call timed out", extra={
                "model": self.model_name,
                "timeout": self.timeout,
                "duration_ms": duration_ms,
            })
            raise ModelClientError(f"模型调用超时 ({self.timeout}s)") from e

        except httpx.HTTPStatusError as e:
            duration_ms = int((time.time() - start_time) * 1000)
            logger.error("Model call HTTP error", extra={
                "model": self.model_name,
                "status_code": e.response.status_code,
                "response": e.response.text[:500],
                "duration_ms": duration_ms,
            })
            raise ModelClientError(f"模型调用返回错误: HTTP {e.response.status_code}") from e

        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            logger.error("Model call failed", extra={
                "model": self.model_name,
                "error": str(e),
                "duration_ms": duration_ms,
            })
            raise ModelClientError(f"模型调用失败: {str(e)}") from e


# Singleton
model_client = ModelClient()
