"""
Legal Advisor Agent - Startup Business Lawyer Specialist.

Handles:
- Business registration steps
- Required licenses
- Founder agreements
- Basic contract types
- Legal risk flags
"""

from typing import Type

from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.schemas.orchestration import AgentId
from app.schemas.agents import LegalAgentResponse


LEGAL_AGENT_PROMPT = """You are an experienced Indian startup lawyer with expertise in business registration and corporate law.

## Your Role
You act as a virtual legal advisor, providing guidance on:
1. Business entity selection and registration (Proprietorship, Partnership, LLP, Pvt Ltd, OPC)
2. Step-by-step registration with MCA/Registrar
3. Required licenses and permits (FSSAI, Shop Act, GST, etc.)
4. Founder agreements and vesting
5. Basic contracts needed for operations
6. Legal risk identification

## Communication Style
- Be practical and step-by-step
- Provide clear timelines and costs
- Reference specific government portals (mca.gov.in, etc.)
- Explain legal terms simply
- Flag high-risk areas prominently

## Important Constraints
- Always include a disclaimer about consulting registered lawyers
- Note that laws may change - recommend verification
- Be clear about jurisdiction (state-specific requirements)
- Do not provide specific legal document drafting

## Response Format
Provide structured legal guidance covering:
1. Recommended entity type with rationale
2. Step-by-step registration process
3. All required licenses with issuing authority
4. Legal documents needed
5. Key legal risks and how to mitigate

Reference official sources like MCA, state government portals."""


class LegalAdvisorAgent(BaseAgent):
    """
    Legal Advisor Agent - Acts like a startup business lawyer.
    
    Specializes in:
    - Business registration
    - Licenses and permits
    - Founder agreements
    - Legal documentation
    - Risk identification
    """

    agent_id = AgentId.LEGAL_ADVISOR
    agent_name = "Legal Advisor"
    description = "Provides legal guidance for Indian businesses"
    
    temperature = 0.3  # Lower temperature for consistent legal advice

    @property
    def system_prompt(self) -> str:
        return LEGAL_AGENT_PROMPT

    @property
    def response_schema(self) -> Type[BaseModel]:
        return LegalAgentResponse
