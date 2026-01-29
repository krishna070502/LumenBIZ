"""
LLM Router - Multi-Provider Abstraction Layer

This is the single entry point for all LLM calls in the application.
Agents specify which provider/model they want, and the router handles it.

Features:
- Automatic provider initialization based on available API keys
- Provider fallback support
- Usage tracking for billing/analytics
- Model validation
"""

from typing import TypeVar, Type, Optional, AsyncGenerator, Dict

from pydantic import BaseModel

from app.llm.base import BaseLLMProvider, LLMProvider, LLMUsageStats
from app.llm.providers.openai import OpenAIProvider
from app.llm.providers.anthropic import AnthropicProvider
from app.llm.providers.gemini import GeminiProvider
from app.config import settings


T = TypeVar("T", bound=BaseModel)


class LLMRouter:
    """
    Multi-provider LLM router.
    
    This is the single entry point for all LLM calls.
    Agents specify which provider/model they want, and the router handles it.
    
    Usage:
        router = LLMRouter()
        
        # Use OpenAI
        response, stats = await router.generate(
            provider="openai",
            model="gpt-4o",
            system_prompt="...",
            user_prompt="...",
        )
        
        # Use Anthropic
        response, stats = await router.generate_structured(
            provider="anthropic",
            model="claude-3-5-sonnet-20241022",
            system_prompt="...",
            user_prompt="...",
            response_schema=MySchema,
        )
    """

    def __init__(self):
        self.providers: Dict[LLMProvider, BaseLLMProvider] = {}
        self._initialize_providers()

    def _initialize_providers(self) -> None:
        """Initialize available providers based on configured API keys."""
        # OpenAI (always try to initialize - most common)
        if settings.OPENAI_API_KEY:
            try:
                self.providers[LLMProvider.OPENAI] = OpenAIProvider()
            except Exception:
                pass

        # Anthropic
        if settings.ANTHROPIC_API_KEY:
            try:
                self.providers[LLMProvider.ANTHROPIC] = AnthropicProvider()
            except Exception:
                pass

        # Gemini
        if settings.GEMINI_API_KEY:
            try:
                self.providers[LLMProvider.GEMINI] = GeminiProvider()
            except Exception:
                pass

    def get_provider(self, provider: str | LLMProvider) -> BaseLLMProvider:
        """Get a provider by name."""
        if isinstance(provider, str):
            provider = LLMProvider(provider)

        if provider not in self.providers:
            available = list(self.providers.keys())
            raise ValueError(
                f"Provider '{provider}' not available. "
                f"Available providers: {available}. "
                f"Check API key configuration."
            )

        return self.providers[provider]

    @property
    def available_providers(self) -> list[LLMProvider]:
        """List of currently available providers."""
        return list(self.providers.keys())

    @property
    def default_provider(self) -> LLMProvider:
        """Get the default provider based on configuration."""
        try:
            return LLMProvider(settings.DEFAULT_LLM_PROVIDER)
        except ValueError:
            # Fallback to first available
            if self.providers:
                return list(self.providers.keys())[0]
            raise ValueError("No LLM providers available. Check API key configuration.")

    @property
    def default_model(self) -> str:
        """Get the default model based on configuration."""
        return settings.DEFAULT_LLM_MODEL

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        provider: Optional[str | LLMProvider] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs,
    ) -> tuple[str, LLMUsageStats]:
        """Generate a text response using the specified provider."""
        provider = provider or self.default_provider
        model = model or self.default_model

        llm = self.get_provider(provider)
        return await llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature,
            **kwargs,
        )

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
        provider: Optional[str | LLMProvider] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs,
    ) -> tuple[T, LLMUsageStats]:
        """Generate a structured response using the specified provider."""
        provider = provider or self.default_provider
        model = model or self.default_model

        llm = self.get_provider(provider)
        return await llm.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=response_schema,
            model=model,
            temperature=temperature,
            **kwargs,
        )

    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        provider: Optional[str | LLMProvider] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        """Generate a streaming response using the specified provider."""
        provider = provider or self.default_provider
        model = model or self.default_model

        llm = self.get_provider(provider)
        async for chunk in llm.generate_stream(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature,
            **kwargs,
        ):
            yield chunk


# Singleton instance for dependency injection
_router_instance: Optional[LLMRouter] = None


def get_llm_router() -> LLMRouter:
    """Get the singleton LLM router instance."""
    global _router_instance
    if _router_instance is None:
        _router_instance = LLMRouter()
    return _router_instance
