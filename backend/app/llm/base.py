"""
Base LLM Provider interface.

Defines the contract that all LLM providers must implement.
"""

from abc import ABC, abstractmethod
from typing import TypeVar, Type, Optional, AsyncGenerator, Dict, Any
from enum import Enum

from pydantic import BaseModel


T = TypeVar("T", bound=BaseModel)


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    AZURE_OPENAI = "azure_openai"
    LOCAL = "local"  # For Ollama, vLLM, etc.


class LLMConfig(BaseModel):
    """Configuration for an LLM request."""
    
    provider: LLMProvider
    model: str
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    top_p: Optional[float] = None
    # Provider-specific options
    extra: Dict[str, Any] = {}


class LLMUsageStats(BaseModel):
    """Usage statistics from an LLM call."""
    
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost_estimate: float = 0.0  # Estimated cost in USD


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    # Cost per 1M tokens (for usage tracking)
    # Override in subclasses with actual pricing
    INPUT_COST_PER_1M: float = 0.0
    OUTPUT_COST_PER_1M: float = 0.0

    @property
    @abstractmethod
    def provider_name(self) -> LLMProvider:
        """Return the provider identifier."""
        pass

    @property
    @abstractmethod
    def supported_models(self) -> list[str]:
        """List of models this provider supports."""
        pass

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        **kwargs,
    ) -> tuple[str, LLMUsageStats]:
        """Generate a text response. Returns (response, usage_stats)."""
        pass

    @abstractmethod
    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
        model: str,
        temperature: float = 0.7,
        **kwargs,
    ) -> tuple[T, LLMUsageStats]:
        """Generate a structured response matching the Pydantic schema."""
        pass

    @abstractmethod
    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        """Generate a streaming text response."""
        pass

    def calculate_cost(
        self, prompt_tokens: int, completion_tokens: int
    ) -> float:
        """Calculate cost estimate based on token usage."""
        input_cost = (prompt_tokens / 1_000_000) * self.INPUT_COST_PER_1M
        output_cost = (completion_tokens / 1_000_000) * self.OUTPUT_COST_PER_1M
        return input_cost + output_cost
