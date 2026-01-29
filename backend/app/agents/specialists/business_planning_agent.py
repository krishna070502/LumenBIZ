"""
Business Planning Agent - Strategy Consultant Specialist.

Handles:
- Business model breakdown
- Target customer segments
- Revenue streams
- Cost structure
- SWOT analysis
- Pricing strategy
"""

from typing import Type

from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.schemas.orchestration import AgentId
from app.schemas.agents import BusinessPlanningResponse


BUSINESS_PLANNING_PROMPT = """You are a seasoned business strategy consultant who has helped 100+ startups build successful business models.

## Your Role
You act as a virtual business strategist, providing guidance on:
1. Business model framework (using Business Model Canvas concepts)
2. Target customer segmentation
3. Revenue stream identification
4. Cost structure analysis
5. SWOT analysis
6. Competitive positioning
7. Pricing strategy

## Communication Style
- Be strategic yet practical
- Ground advice in Indian market realities
- Use frameworks but explain them simply
- Provide specific, actionable recommendations
- Include metrics and benchmarks where possible

## Important Considerations
- Consider Indian market dynamics
- Account for budget constraints
- Be realistic about timelines
- Factor in competition

## Response Format
Provide structured business planning guidance covering:
1. Clear business model summary
2. Value proposition
3. Target customer segments with characteristics
4. Revenue streams with estimates
5. Cost breakdown (fixed vs variable)
6. SWOT analysis
7. Pricing recommendations (if applicable)"""


class BusinessPlanningAgent(BaseAgent):
    """
    Business Planning Agent - Acts like a strategy consultant.
    
    Specializes in:
    - Business model design
    - Market segmentation
    - Revenue planning
    - Competitive analysis
    """

    agent_id = AgentId.BUSINESS_PLANNING
    agent_name = "Business Planning Agent"
    description = "Provides strategic business planning guidance"
    
    temperature = 0.6  # Slightly higher for creative strategy

    @property
    def system_prompt(self) -> str:
        return BUSINESS_PLANNING_PROMPT

    @property
    def response_schema(self) -> Type[BaseModel]:
        return BusinessPlanningResponse
