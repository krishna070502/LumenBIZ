"""
OpenAI LLM Provider.

Supports OpenAI API, Azure OpenAI, and other OpenAI-compatible APIs.
"""

from typing import TypeVar, Type, Optional, AsyncGenerator

from pydantic import BaseModel
from openai import AsyncOpenAI

from app.config import settings
from app.llm.base import BaseLLMProvider, LLMProvider, LLMUsageStats


T = TypeVar("T", bound=BaseModel)


class OpenAIProvider(BaseLLMProvider):
    """OpenAI API provider (also works with Azure OpenAI and compatibles)."""

    # Pricing for GPT-4o (as of 2024)
    INPUT_COST_PER_1M = 2.50  # $2.50 per 1M input tokens
    OUTPUT_COST_PER_1M = 10.00  # $10.00 per 1M output tokens

    MODELS = {
        "gpt-4o": {"input": 2.50, "output": 10.00},
        "gpt-4o-mini": {"input": 0.15, "output": 0.60},
        "gpt-4-turbo": {"input": 10.00, "output": 30.00},
        "gpt-4": {"input": 30.00, "output": 60.00},
        "gpt-3.5-turbo": {"input": 0.50, "output": 1.50},
        "o1": {"input": 15.00, "output": 60.00},
        "o1-mini": {"input": 3.00, "output": 12.00},
    }

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        self.client = AsyncOpenAI(
            api_key=api_key or settings.OPENAI_API_KEY,
            base_url=base_url or settings.OPENAI_BASE_URL,
        )

    @property
    def provider_name(self) -> LLMProvider:
        return LLMProvider.OPENAI

    @property
    def supported_models(self) -> list[str]:
        return list(self.MODELS.keys())

    def _get_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        """Get cost for specific model."""
        pricing = self.MODELS.get(model, {"input": 2.50, "output": 10.00})
        input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
        output_cost = (completion_tokens / 1_000_000) * pricing["output"]
        return input_cost + output_cost

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        **kwargs,
    ) -> tuple[str, LLMUsageStats]:
        response = await self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            **kwargs,
        )

        usage = response.usage
        stats = LLMUsageStats(
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            total_tokens=usage.total_tokens if usage else 0,
            cost_estimate=self._get_cost(
                model,
                usage.prompt_tokens if usage else 0,
                usage.completion_tokens if usage else 0,
            ),
        )

        return response.choices[0].message.content, stats

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
        model: str,
        temperature: float = 0.7,
        **kwargs,
    ) -> tuple[T, LLMUsageStats]:
        response = await self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": response_schema.__name__,
                    "schema": response_schema.model_json_schema(),
                    "strict": True,
                },
            },
            temperature=temperature,
            **kwargs,
        )

        usage = response.usage
        stats = LLMUsageStats(
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            total_tokens=usage.total_tokens if usage else 0,
            cost_estimate=self._get_cost(
                model,
                usage.prompt_tokens if usage else 0,
                usage.completion_tokens if usage else 0,
            ),
        )

        content = response.choices[0].message.content
        return response_schema.model_validate_json(content), stats

    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        stream = await self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            stream=True,
            **kwargs,
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
