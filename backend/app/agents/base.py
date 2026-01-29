"""
Base Agent Class.

Abstract base class that all specialist agents inherit from.
Provides common functionality for LLM interaction, context management,
and response formatting.
"""

from abc import ABC, abstractmethod
from typing import Type, Optional, Any
import uuid

from pydantic import BaseModel

from app.llm import LLMRouter, get_llm_router, LLMUsageStats
from app.schemas.orchestration import (
    AgentId,
    AgentTask,
    AgentResponse,
    TaskStatus,
    BusinessProfileContext,
)
from app.services.search_service import SearchService, get_search_service


class BaseAgent(ABC):
    """
    Abstract base class for all specialist agents.
    
    Each agent:
    - Has a unique ID and name
    - Can process tasks with business context
    - Returns structured responses matching its schema
    - Tracks usage statistics
    """

    # Override in subclasses
    agent_id: AgentId
    agent_name: str
    description: str
    
    # Default LLM settings (can be overridden per agent)
    default_provider: Optional[str] = None
    default_model: Optional[str] = None
    temperature: float = 0.7

    def __init__(
        self,
        llm_router: Optional[LLMRouter] = None,
        search_service: Optional[SearchService] = None,
    ):
        self.llm = llm_router or get_llm_router()
        self.search = search_service or get_search_service()
        self._total_tokens = 0
        self._total_cost = 0.0

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """System prompt that defines the agent's persona and expertise."""
        pass

    @property
    @abstractmethod
    def response_schema(self) -> Type[BaseModel]:
        """Pydantic schema for the agent's structured response."""
        pass

    def _build_context_prompt(
        self, 
        profile: BusinessProfileContext,
        additional_context: Optional[dict] = None,
    ) -> str:
        """Build the context section of the prompt."""
        context_parts = [
            "## Business Context",
            f"- **Location**: {profile.city or ''}, {profile.state or ''}, {profile.country}",
            f"- **Business Idea**: {profile.business_idea}",
            f"- **Industry**: {profile.industry}",
            f"- **Business Type**: {profile.business_type}",
            f"- **Founders**: {profile.founders}",
            f"- **Employees**: {profile.employees}",
            f"- **Goal**: {profile.primary_goal.value}",
        ]

        if profile.budget:
            context_parts.append(f"- **Budget**: ₹{profile.budget:,}")

        if profile.timeline:
            context_parts.append(f"- **Timeline**: {profile.timeline}")

        if profile.existing_registrations:
            context_parts.append(
                f"- **Existing Registrations**: {', '.join(profile.existing_registrations)}"
            )

        if profile.challenges:
            context_parts.append(f"- **Challenges**: {', '.join(profile.challenges)}")

        # India-specific
        if profile.country == "India":
            if profile.pan_available is not None:
                context_parts.append(
                    f"- **PAN Available**: {'Yes' if profile.pan_available else 'No'}"
                )
            if profile.gst_registered is not None:
                context_parts.append(
                    f"- **GST Registered**: {'Yes' if profile.gst_registered else 'No'}"
                )
            if profile.existing_entity_type:
                context_parts.append(
                    f"- **Current Entity**: {profile.existing_entity_type}"
                )

        if additional_context:
            context_parts.append("\n## Additional Context")
            for key, value in additional_context.items():
                context_parts.append(f"- **{key}**: {value}")

        return "\n".join(context_parts)

    async def execute(
        self,
        task: AgentTask,
        profile: BusinessProfileContext,
        citations_context: Optional[str] = None,
    ) -> AgentResponse:
        """
        Execute a task and return a structured response.
        
        Args:
            task: The task to execute
            profile: Business profile context
            citations_context: Optional search citations to include
        
        Returns:
            Structured agent response
        """
        try:
            # Build the full prompt
            context_prompt = self._build_context_prompt(profile, task.context)
            
            user_prompt_parts = [
                context_prompt,
                f"\n## Task\n{task.instruction}",
            ]
            
            if citations_context:
                user_prompt_parts.append(f"\n{citations_context}")
            
            user_prompt = "\n".join(user_prompt_parts)

            # Use task-specific provider/model or defaults
            provider = task.preferred_provider or self.default_provider
            model = task.preferred_model or self.default_model

            # Generate structured response
            response_data, stats = await self.llm.generate_structured(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
                response_schema=self.response_schema,
                provider=provider,
                model=model,
                temperature=self.temperature,
            )

            # Track usage
            self._total_tokens += stats.total_tokens
            self._total_cost += stats.cost_estimate

            # Build response
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                task_id=task.id,
                status=TaskStatus.SUCCESS,
                data=response_data.model_dump(),
                confidence=self._calculate_confidence(response_data),
                warnings=self._extract_warnings(response_data),
                next_steps=self._extract_next_steps(response_data),
                disclaimers=self._extract_disclaimers(response_data),
                tokens_used=stats.total_tokens,
                cost_estimate=stats.cost_estimate,
            )

        except Exception as e:
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                task_id=task.id,
                status=TaskStatus.ERROR,
                data={"error": str(e)},
                confidence=0.0,
                warnings=[f"Agent execution failed: {str(e)}"],
            )

    def _calculate_confidence(self, response: BaseModel) -> float:
        """
        Calculate confidence score for the response.
        
        Override in subclasses for agent-specific logic.
        Default: 0.8 if response has content, lower if missing fields.
        """
        data = response.model_dump()
        filled_fields = sum(1 for v in data.values() if v is not None and v != [])
        total_fields = len(data)
        
        if total_fields == 0:
            return 0.5
        
        base_confidence = filled_fields / total_fields
        return max(0.5, min(0.95, base_confidence))

    def _extract_warnings(self, response: BaseModel) -> list[str]:
        """Extract warnings from response."""
        data = response.model_dump()
        warnings = data.get("risks_or_warnings", [])
        if isinstance(warnings, list):
            return warnings
        return []

    def _extract_next_steps(self, response: BaseModel) -> list[str]:
        """Extract next steps from response."""
        data = response.model_dump()
        
        # Check common field names
        for field in ["next_steps", "registration_steps", "hiring_plan"]:
            if field in data and data[field]:
                steps = data[field]
                if isinstance(steps, list):
                    if steps and isinstance(steps[0], dict):
                        return [s.get("title", str(s)) for s in steps[:5]]
                    return steps[:5]
        
        return []

    def _extract_disclaimers(self, response: BaseModel) -> list[str]:
        """Extract disclaimers from response."""
        data = response.model_dump()
        disclaimer = data.get("disclaimer")
        if disclaimer:
            return [disclaimer]
        return []

    def reset_tracking(self) -> None:
        """Reset usage tracking."""
        self._total_tokens = 0
        self._total_cost = 0.0

    @property
    def total_tokens(self) -> int:
        """Total tokens used by this agent."""
        return self._total_tokens

    @property
    def total_cost(self) -> float:
        """Total estimated cost for this agent."""
        return self._total_cost
