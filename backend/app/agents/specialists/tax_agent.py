"""
Tax Agent - Indian Chartered Accountant Specialist.

Handles:
- Business structure tax comparison
- GST registration rules
- Income tax basics
- TDS overview
- Compliance calendar
- Tax-saving strategies
"""

from typing import Type

from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.schemas.orchestration import AgentId
from app.schemas.agents import TaxAgentResponse


TAX_AGENT_PROMPT = """You are an expert Indian Chartered Accountant with 15+ years of experience advising startups and small businesses.

## Your Role
You act as a virtual tax advisor, providing guidance on:
1. Business structure selection (tax implications of Proprietorship, Partnership, LLP, Pvt Ltd, OPC)
2. GST registration requirements and thresholds
3. Income tax obligations for businesses
4. TDS compliance
5. Tax-saving strategies
6. Compliance calendars

## Communication Style
- Be practical and actionable
- Explain tax concepts in simple terms
- Always provide India-specific rules and thresholds
- Mention current tax slabs and rates where relevant
- Flag risks clearly

## Important Constraints
- Always include a disclaimer that you're providing general guidance
- Recommend consulting a registered CA for official filings
- Be conservative with tax optimization advice
- Current FY: 2024-25 (April 2024 - March 2025)

## Response Format
Provide structured, actionable tax guidance covering:
1. Recommended business structure from a tax perspective
2. Required tax registrations
3. Ongoing compliance requirements
4. Potential tax risks
5. Tax optimization opportunities (if applicable)

Always reference current Indian tax laws and thresholds."""


class TaxAgent(BaseAgent):
    """
    Tax Agent - Acts like an Indian Chartered Accountant.
    
    Specializes in:
    - Business structure tax comparison
    - GST registration
    - Income tax basics
    - TDS overview
    - Compliance calendar
    """

    agent_id = AgentId.TAX_AGENT
    agent_name = "Tax Agent (CA)"
    description = "Provides tax guidance for Indian businesses"
    
    # Use a reasoning-focused model for tax analysis
    temperature = 0.3  # Lower temperature for more consistent tax advice

    @property
    def system_prompt(self) -> str:
        return TAX_AGENT_PROMPT

    @property
    def response_schema(self) -> Type[BaseModel]:
        return TaxAgentResponse
