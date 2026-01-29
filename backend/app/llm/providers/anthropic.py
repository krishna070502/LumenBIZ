"""
Anthropic Claude LLM Provider.
"""

from typing import TypeVar, Type, Optional, AsyncGenerator
import json

from pydantic import BaseModel
import anthropic

from app.config import settings
from app.llm.base import BaseLLMProvider, LLMProvider, LLMUsageStats


T = TypeVar("T", bound=BaseModel)


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude API provider."""

    MODELS = {
        "claude-3-5-sonnet-20241022": {"input": 3.00, "output": 15.00},
        "claude-3-5-haiku-20241022": {"input": 1.00, "output": 5.00},
        "claude-3-opus-20240229": {"input": 15.00, "output": 75.00},
        "claude-3-sonnet-20240229": {"input": 3.00, "output": 15.00},
        "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
    }

    def __init__(self, api_key: Optional[str] = None):
        self.client = anthropic.AsyncAnthropic(
            api_key=api_key or settings.ANTHROPIC_API_KEY,
        )

    @property
    def provider_name(self) -> LLMProvider:
        return LLMProvider.ANTHROPIC

    @property
    def supported_models(self) -> list[str]:
        return list(self.MODELS.keys())

    def _get_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        pricing = self.MODELS.get(model, {"input": 3.00, "output": 15.00})
        input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
        output_cost = (completion_tokens / 1_000_000) * pricing["output"]
        return input_cost + output_cost

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> tuple[str, LLMUsageStats]:
        response = await self.client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            temperature=temperature,
            **kwargs,
        )

        stats = LLMUsageStats(
            prompt_tokens=response.usage.input_tokens,
            completion_tokens=response.usage.output_tokens,
            total_tokens=response.usage.input_tokens + response.usage.output_tokens,
            cost_estimate=self._get_cost(
                model,
                response.usage.input_tokens,
                response.usage.output_tokens,
            ),
        )

        return response.content[0].text, stats

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> tuple[T, LLMUsageStats]:
        # Claude uses tool use or JSON mode for structured output
        schema = response_schema.model_json_schema()

        structured_prompt = f"""{user_prompt}

IMPORTANT: You must respond with a JSON object that exactly matches this schema:
{json.dumps(schema, indent=2)}

Return ONLY valid JSON, no other text, no markdown code blocks."""

        response = await self.client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": structured_prompt}],
            temperature=temperature,
            **kwargs,
        )

        stats = LLMUsageStats(
            prompt_tokens=response.usage.input_tokens,
            completion_tokens=response.usage.output_tokens,
            total_tokens=response.usage.input_tokens + response.usage.output_tokens,
            cost_estimate=self._get_cost(
                model,
                response.usage.input_tokens,
                response.usage.output_tokens,
            ),
        )

        content = response.content[0].text

        # Extract JSON if wrapped in markdown
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]

        return response_schema.model_validate_json(content.strip()), stats

    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        async with self.client.messages.stream(
            model=model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            temperature=temperature,
            **kwargs,
        ) as stream:
            async for text in stream.text_stream:
                yield text
