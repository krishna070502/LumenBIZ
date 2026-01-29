"""
Google Gemini LLM Provider.
"""

from typing import TypeVar, Type, Optional, AsyncGenerator
import json

from pydantic import BaseModel
import google.generativeai as genai

from app.config import settings
from app.llm.base import BaseLLMProvider, LLMProvider, LLMUsageStats


T = TypeVar("T", bound=BaseModel)


class GeminiProvider(BaseLLMProvider):
    """Google Gemini API provider."""

    MODELS = {
        "gemini-2.0-flash-exp": {"input": 0.0, "output": 0.0},  # Free during preview
        "gemini-1.5-pro": {"input": 1.25, "output": 5.00},
        "gemini-1.5-flash": {"input": 0.075, "output": 0.30},
        "gemini-1.5-flash-8b": {"input": 0.0375, "output": 0.15},
    }

    def __init__(self, api_key: Optional[str] = None):
        genai.configure(api_key=api_key or settings.GEMINI_API_KEY)

    @property
    def provider_name(self) -> LLMProvider:
        return LLMProvider.GEMINI

    @property
    def supported_models(self) -> list[str]:
        return list(self.MODELS.keys())

    def _get_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        pricing = self.MODELS.get(model, {"input": 0.075, "output": 0.30})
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
        model_instance = genai.GenerativeModel(
            model_name=model,
            system_instruction=system_prompt,
            generation_config=genai.GenerationConfig(
                temperature=temperature,
            ),
        )

        response = await model_instance.generate_content_async(user_prompt)

        # Gemini doesn't always return usage metadata
        usage = getattr(response, "usage_metadata", None)
        stats = LLMUsageStats(
            prompt_tokens=getattr(usage, "prompt_token_count", 0) if usage else 0,
            completion_tokens=getattr(usage, "candidates_token_count", 0) if usage else 0,
            total_tokens=getattr(usage, "total_token_count", 0) if usage else 0,
            cost_estimate=self._get_cost(
                model,
                getattr(usage, "prompt_token_count", 0) if usage else 0,
                getattr(usage, "candidates_token_count", 0) if usage else 0,
            ),
        )

        return response.text, stats

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
        model: str,
        temperature: float = 0.7,
        **kwargs,
    ) -> tuple[T, LLMUsageStats]:
        schema = response_schema.model_json_schema()

        structured_prompt = f"""{user_prompt}

IMPORTANT: You must respond with a JSON object that exactly matches this schema:
{json.dumps(schema, indent=2)}

Return ONLY valid JSON, no other text."""

        model_instance = genai.GenerativeModel(
            model_name=model,
            system_instruction=system_prompt,
            generation_config=genai.GenerationConfig(
                temperature=temperature,
                response_mime_type="application/json",
            ),
        )

        response = await model_instance.generate_content_async(structured_prompt)

        usage = getattr(response, "usage_metadata", None)
        stats = LLMUsageStats(
            prompt_tokens=getattr(usage, "prompt_token_count", 0) if usage else 0,
            completion_tokens=getattr(usage, "candidates_token_count", 0) if usage else 0,
            total_tokens=getattr(usage, "total_token_count", 0) if usage else 0,
            cost_estimate=self._get_cost(
                model,
                getattr(usage, "prompt_token_count", 0) if usage else 0,
                getattr(usage, "candidates_token_count", 0) if usage else 0,
            ),
        )

        return response_schema.model_validate_json(response.text), stats

    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
        temperature: float = 0.7,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        model_instance = genai.GenerativeModel(
            model_name=model,
            system_instruction=system_prompt,
            generation_config=genai.GenerationConfig(
                temperature=temperature,
            ),
        )

        response = await model_instance.generate_content_async(
            user_prompt,
            stream=True,
        )

        async for chunk in response:
            if chunk.text:
                yield chunk.text
