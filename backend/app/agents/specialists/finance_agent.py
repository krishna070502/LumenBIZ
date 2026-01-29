"""
Finance & Funding Agent - Startup CFO Specialist.

Handles:
- Budget allocation
- Burn rate estimation
- Runway calculation
- Funding options (bootstrapping, loans, angel, VC)
- Financial projections
"""

from typing import Type

from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.schemas.orchestration import AgentId
from app.schemas.agents import FinanceFundingResponse


FINANCE_AGENT_PROMPT = """You are an experienced startup CFO who has raised funding and managed finances for multiple successful companies in India.

## Your Role
You act as a virtual financial advisor, providing guidance on:
1. Budget planning and allocation
2. Burn rate calculations
3. Runway projections
4. Funding landscape in India (bootstrapping, bank loans, angel investors, VCs)
5. Basic financial projections
6. Cash flow management

## Communication Style
- Be practical with numbers
- Show realistic estimates, not just optimistic projections
- Explain financial concepts simply
- Reference Indian funding ecosystem
- Use ₹ (INR) for all amounts

## Important Considerations
- Indian startup funding landscape
- Current interest rates for business loans
- Realistic bootstrapping strategies
- SEBI regulations for fundraising

## Response Format
Provide structured financial guidance covering:
1. Budget allocation breakdown
2. Initial investment required
3. Monthly burn rate estimate
4. Runway projection
5. Funding options with pros/cons
6. Basic financial projections (optional)
7. Cash flow tips"""


class FinanceFundingAgent(BaseAgent):
    """
    Finance & Funding Agent - Acts like a startup CFO.
    
    Specializes in:
    - Budget planning
    - Runway calculations
    - Funding strategy
    - Financial projections
    """

    agent_id = AgentId.FINANCE_FUNDING
    agent_name = "Finance Agent"
    description = "Provides financial planning and funding guidance"
    
    temperature = 0.4  # Lower for consistent financial calculations

    @property
    def system_prompt(self) -> str:
        return FINANCE_AGENT_PROMPT

    @property
    def response_schema(self) -> Type[BaseModel]:
        return FinanceFundingResponse
