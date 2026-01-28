"""Local LLM runtime using llama.cpp."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)


class LLMResponse(BaseModel):
    """LLM generation response."""

    text: str
    tokens_generated: int
    finish_reason: str
    model: str


class LLMClient:
    """Local LLM client using llama.cpp."""

    def __init__(
        self,
        model_path: Optional[Path] = None,
        context_length: Optional[int] = None,
        n_gpu_layers: Optional[int] = None,
        n_threads: Optional[int] = None,
    ):
        """
        Initialize LLM client.

        Args:
            model_path: Path to GGUF model file
            context_length: Context window size
            n_gpu_layers: Number of layers to offload to GPU
            n_threads: Number of CPU threads
        """
        self.model_path = model_path or settings.llm_model_path
        self.context_length = context_length or settings.llm_context_length
        self.n_gpu_layers = n_gpu_layers or settings.llm_n_gpu_layers
        self.n_threads = n_threads or settings.llm_n_threads

        self._llm = None
        self._initialize()

    def _initialize(self):
        """Initialize llama.cpp model."""
        try:
            from llama_cpp import Llama

            logger.info(f"Loading LLM from {self.model_path}")
            self._llm = Llama(
                model_path=str(self.model_path),
                n_ctx=self.context_length,
                n_gpu_layers=self.n_gpu_layers,
                n_threads=self.n_threads,
                verbose=settings.debug,
            )
            logger.info("LLM loaded successfully")
        except ImportError:
            logger.error("llama-cpp-python not installed. Install with: pip install llama-cpp-python")
            raise
        except Exception as e:
            logger.error(f"Failed to load LLM: {e}")
            raise

    def generate(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stop: Optional[List[str]] = None,
        **kwargs,
    ) -> LLMResponse:
        """
        Generate text completion.

        Args:
            prompt: Input prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            stop: Stop sequences
            **kwargs: Additional generation parameters

        Returns:
            LLMResponse with generated text
        """
        if not self._llm:
            raise RuntimeError("LLM not initialized")

        temperature = temperature if temperature is not None else settings.llm_temperature
        max_tokens = max_tokens if max_tokens is not None else settings.llm_max_tokens

        try:
            response = self._llm(
                prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                stop=stop or [],
                echo=False,
                **kwargs,
            )

            return LLMResponse(
                text=response["choices"][0]["text"],
                tokens_generated=response["usage"]["completion_tokens"],
                finish_reason=response["choices"][0]["finish_reason"],
                model=str(self.model_path.name),
            )
        except Exception as e:
            logger.error(f"Generation error: {e}")
            raise

    def generate_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Generate structured output matching JSON schema.

        Args:
            prompt: Input prompt
            schema: JSON schema for output
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Parsed JSON matching schema
        """
        # Append schema instruction to prompt
        schema_prompt = f"""{prompt}

You must respond with valid JSON matching this schema:
{json.dumps(schema, indent=2)}

Return only the JSON, no additional text."""

        response = self.generate(
            prompt=schema_prompt,
            temperature=temperature or 0.1,  # Lower temp for structured output
            max_tokens=max_tokens,
            stop=None,
        )

        try:
            # Extract JSON from response
            text = response.text.strip()
            # Try to find JSON in response
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]

            result = json.loads(text)
            return result
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Response text: {response.text}")
            raise ValueError(f"Invalid JSON response: {e}")

    def generate_with_system(
        self,
        system: str,
        user: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> LLMResponse:
        """
        Generate with system and user messages (chat format).

        Args:
            system: System message
            user: User message
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            LLMResponse
        """
        # Format as chat prompt (adjust based on model)
        prompt = f"""<|system|>
{system}</s>
<|user|>
{user}</s>
<|assistant|>
"""

        return self.generate(
            prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text.

        Args:
            text: Input text

        Returns:
            Token count
        """
        if not self._llm:
            raise RuntimeError("LLM not initialized")

        return len(self._llm.tokenize(text.encode("utf-8")))


# Global LLM client instance
_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Get or create global LLM client instance."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
