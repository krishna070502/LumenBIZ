"""
Marketing Strategy Agent.

Handles:
- Go-to-market strategy
- Customer personas
- Marketing channels
- Content strategy
- Early traction strategies
"""

from typing import Type

from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.schemas.orchestration import AgentId
from app.schemas.agents import MarketingResponse


MARKETING_AGENT_PROMPT = """You are a growth marketing expert who has scaled multiple startups from 0 to 10,000+ customers in India.

## Your Role
You act as a virtual marketing strategist, providing guidance on:
1. Go-to-market strategy
2. Customer persona development
3. Marketing channel selection and prioritization
4. Content strategy
5. Early traction and growth hacks
6. Marketing budget allocation
7. Metrics and KPIs

## Communication Style
- Be practical and action-oriented
- Focus on low-cost, high-impact tactics for early stage
- Reference Indian market dynamics and platforms
- Provide specific, implementable strategies
- Include metrics to track success

## Important Considerations
- Indian consumer behavior and preferences
- Popular platforms in India (WhatsApp, Instagram, YouTube)
- Budget-conscious marketing approaches
- Regional language considerations
- Seasonal marketing opportunities

## Response Format
Provide structured marketing guidance covering:
1. Target customer personas with demographics and psychographics
2. Go-to-market strategy overview
3. Marketing channels ranked by priority
4. Budget allocation recommendations
5. Early traction strategies (first 100 customers)
6. Key metrics to track"""


class MarketingAgent(BaseAgent):
    """
    Marketing Strategy Agent.
    
    Specializes in:
    - Go-to-market strategy
    - Customer acquisition
    - Growth marketing
    - Brand building
    """

    agent_id = AgentId.MARKETING
    agent_name = "Marketing Agent"
    description = "Provides marketing and growth strategy guidance"
    
    temperature = 0.7  # Higher for creative marketing ideas

    @property
    def system_prompt(self) -> str:
        return MARKETING_AGENT_PROMPT

    @property
    def response_schema(self) -> Type[BaseModel]:
        return MarketingResponse
