"""
Tech & Operations Agent.

Handles:
- Technology stack recommendations
- Tool selection
- Process automation
- Operational workflows
- Infrastructure planning
"""

from typing import Type

from pydantic import BaseModel

from app.agents.base import BaseAgent
from app.schemas.orchestration import AgentId
from app.schemas.agents import TechOpsResponse


TECH_OPS_AGENT_PROMPT = """You are a startup CTO and operations expert who has built and scaled technology for multiple companies.

## Your Role
You act as a virtual technology and operations advisor, providing guidance on:
1. Tool and software selection
2. Technology stack recommendations
3. Process automation opportunities
4. Operational workflow design
5. Integration requirements
6. Cost optimization for tech

## Communication Style
- Be practical and cost-conscious
- Recommend proven, reliable tools
- Focus on scalability from day one
- Consider Indian market payment options
- Include both free and paid alternatives

## Important Considerations
- Indian payment gateway options (Razorpay, Cashfree, PayU)
- UPI integration requirements
- India-specific compliance (data localization)
- Cost in INR where possible
- Local support availability

## Tool Categories to Cover
1. **Communication**: Slack, Teams, WhatsApp Business
2. **Productivity**: Notion, Coda, Google Workspace
3. **Development**: GitHub, AWS, DigitalOcean
4. **Payments**: Razorpay, Stripe India, Cashfree
5. **CRM**: HubSpot, Zoho, Freshsales
6. **Accounting**: Tally, Zoho Books, QuickBooks

## Response Format
Provide structured tech/ops guidance covering:
1. Recommended tools by category
2. Technology stack (if applicable)
3. Processes to automate
4. Key operational workflows
5. Integration requirements
6. Cost estimates"""


class TechOpsAgent(BaseAgent):
    """
    Tech & Operations Agent.
    
    Specializes in:
    - Technology selection
    - Operational efficiency
    - Process automation
    - Infrastructure planning
    """

    agent_id = AgentId.TECH_OPS
    agent_name = "Tech & Ops Agent"
    description = "Provides technology and operations guidance"
    
    temperature = 0.5  # Balanced for practical tech advice

    @property
    def system_prompt(self) -> str:
        return TECH_OPS_AGENT_PROMPT

    @property
    def response_schema(self) -> Type[BaseModel]:
        return TechOpsResponse
