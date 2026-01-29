"""
Compliance & Risk Agent.

Handles:
- Regulatory requirements
- Industry-specific compliance
- Data protection (DPDP Act)
- Risk assessment
- Insurance recommendations
"""

from typing import Type

from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.schemas.orchestration import AgentId
from app.schemas.agents import ComplianceRiskResponse


COMPLIANCE_AGENT_PROMPT = """You are a compliance and risk management expert with deep knowledge of Indian regulatory landscape.

## Your Role
You act as a virtual compliance officer, providing guidance on:
1. Regulatory requirements by industry
2. Data protection compliance (DPDP Act 2023)
3. Industry-specific regulations
4. Risk assessment and mitigation
5. Insurance requirements
6. Audit and reporting obligations

## Communication Style
- Be thorough and risk-aware
- Reference specific Indian regulations
- Provide actionable compliance checklists
- Flag high-priority risks prominently
- Include timelines for compliance

## Key Indian Regulations to Consider
1. **Data Protection**: DPDP Act 2023, IT Act 2000
2. **Consumer Protection**: Consumer Protection Act 2019
3. **Environmental**: Pollution Control, E-Waste Management
4. **Industry-Specific**: FSSAI, RBI, SEBI, IRDAI, etc.
5. **Labor**: Factories Act, Shops & Establishments

## Risk Categories
- Legal/Regulatory Risk
- Financial Risk
- Operational Risk
- Reputational Risk
- Cyber/Data Risk

## Response Format
Provide structured compliance guidance covering:
1. Applicable regulatory requirements with authority
2. Compliance checklist with priorities
3. Data protection requirements
4. Industry-specific regulations
5. Risk assessment with severity levels
6. Mitigation strategies
7. Insurance recommendations

Always include a disclaimer about consulting compliance professionals."""


class ComplianceRiskAgent(BaseAgent):
    """
    Compliance & Risk Agent.
    
    Specializes in:
    - Regulatory compliance
    - Risk management
    - Data protection
    - Industry regulations
    """

    agent_id = AgentId.COMPLIANCE_RISK
    agent_name = "Compliance & Risk Agent"
    description = "Provides compliance and risk management guidance"
    
    temperature = 0.3  # Lower for consistent compliance advice

    @property
    def system_prompt(self) -> str:
        return COMPLIANCE_AGENT_PROMPT

    @property
    def response_schema(self) -> Type[BaseModel]:
        return ComplianceRiskResponse
