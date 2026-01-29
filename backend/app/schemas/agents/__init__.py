"""
Specialist Agent Response Schemas.

Defines the structured output format for each specialist agent.
These schemas ensure consistent, structured responses that can be
merged by the orchestrator.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


# =====================================================
# CA / TAX AGENT (India)
# =====================================================

class TaxAgentResponse(BaseModel):
    """
    Response schema for the Tax Agent.
    Acts like an Indian Chartered Accountant.
    """
    
    agent: str = "Tax Agent"
    
    business_structure_recommendation: str = Field(
        description="Recommended business structure with rationale"
    )
    
    structure_comparison: Optional[List[dict]] = Field(
        default=None,
        description="Comparison table of different structures"
    )
    
    tax_registrations_required: List[str] = Field(
        description="Required tax registrations (GST, TAN, etc.)"
    )
    
    ongoing_compliances: List[str] = Field(
        description="Regular compliance requirements"
    )
    
    estimated_tax_burden: Optional[str] = Field(
        default=None, description="Estimated annual tax obligations"
    )
    
    tax_saving_opportunities: Optional[List[str]] = Field(
        default=None, description="Tax optimization strategies"
    )
    
    risks_or_warnings: List[str] = Field(
        description="Tax-related risks or cautions"
    )
    
    disclaimer: str = Field(
        default="This is general guidance. Please consult a registered CA for official tax advice."
    )


# =====================================================
# LEGAL ADVISOR AGENT (India)
# =====================================================

class LegalAgentResponse(BaseModel):
    """
    Response schema for the Legal Advisor Agent.
    Acts like a startup business lawyer.
    """
    
    agent: str = "Legal Advisor"
    
    recommended_entity_type: str = Field(
        description="Recommended legal structure"
    )
    
    registration_steps: List[dict] = Field(
        description="Step-by-step registration process with details"
    )
    
    licenses_required: List[dict] = Field(
        description="Required licenses with issuing authority"
    )
    
    legal_documents_needed: List[str] = Field(
        description="Legal documents to prepare"
    )
    
    founder_agreements: Optional[List[str]] = Field(
        default=None, description="Agreements between founders"
    )
    
    intellectual_property: Optional[str] = Field(
        default=None, description="IP protection recommendations"
    )
    
    risk_notes: List[str] = Field(
        description="Legal risks to be aware of"
    )
    
    disclaimer: str = Field(
        default="This is general guidance. Please consult a registered lawyer for official legal advice."
    )


# =====================================================
# BUSINESS PLANNING AGENT
# =====================================================

class BusinessPlanningResponse(BaseModel):
    """
    Response schema for the Business Planning Agent.
    Acts like a business strategy consultant.
    """
    
    agent: str = "Business Planning Agent"
    
    business_model_summary: str = Field(
        description="Overview of the business model"
    )
    
    value_proposition: str = Field(
        description="Core value proposition"
    )
    
    target_customer_segments: List[dict] = Field(
        description="Customer segments with characteristics"
    )
    
    revenue_streams: List[dict] = Field(
        description="Revenue sources with estimates"
    )
    
    cost_structure: dict = Field(
        description="Fixed and variable costs breakdown"
    )
    
    swot_analysis: dict = Field(
        description="Strengths, Weaknesses, Opportunities, Threats"
    )
    
    pricing_strategy: Optional[str] = Field(
        default=None, description="Pricing recommendations"
    )
    
    key_metrics: Optional[List[str]] = Field(
        default=None, description="KPIs to track"
    )
    
    competitive_landscape: Optional[str] = Field(
        default=None, description="Competition analysis"
    )


# =====================================================
# FINANCE & FUNDING AGENT
# =====================================================

class FinanceFundingResponse(BaseModel):
    """
    Response schema for the Finance & Funding Agent.
    Acts like a startup CFO.
    """
    
    agent: str = "Finance Agent"
    
    budget_allocation: dict = Field(
        description="Recommended budget breakdown by category"
    )
    
    initial_investment_required: str = Field(
        description="Total initial capital needed"
    )
    
    burn_rate_estimate: str = Field(
        description="Monthly burn rate projection"
    )
    
    runway_projection: str = Field(
        description="How long funding will last"
    )
    
    funding_options: List[dict] = Field(
        description="Funding sources with pros/cons"
    )
    
    financial_projections: Optional[dict] = Field(
        default=None, description="Revenue/expense projections"
    )
    
    break_even_analysis: Optional[str] = Field(
        default=None, description="Time to profitability"
    )
    
    cash_flow_tips: Optional[List[str]] = Field(
        default=None, description="Cash flow management advice"
    )


# =====================================================
# MARKETING STRATEGY AGENT
# =====================================================

class MarketingResponse(BaseModel):
    """
    Response schema for the Marketing Strategy Agent.
    """
    
    agent: str = "Marketing Agent"
    
    customer_personas: List[dict] = Field(
        description="Target customer personas with details"
    )
    
    go_to_market_strategy: str = Field(
        description="Overall GTM approach"
    )
    
    marketing_channels: List[dict] = Field(
        description="Recommended channels with priority"
    )
    
    budget_allocation: dict = Field(
        description="Marketing budget split by channel"
    )
    
    early_traction_strategies: List[str] = Field(
        description="Quick wins for initial customers"
    )
    
    content_strategy: Optional[str] = Field(
        default=None, description="Content marketing approach"
    )
    
    metrics_to_track: Optional[List[str]] = Field(
        default=None, description="Marketing KPIs"
    )


# =====================================================
# HR & HIRING AGENT
# =====================================================

class HRHiringResponse(BaseModel):
    """
    Response schema for the HR & Hiring Agent.
    """
    
    agent: str = "HR Agent"
    
    hiring_plan: List[dict] = Field(
        description="Recommended hires with priority"
    )
    
    employment_type_guidance: str = Field(
        description="Contractor vs employee considerations"
    )
    
    compensation_benchmarks: Optional[dict] = Field(
        default=None, description="Salary ranges for roles"
    )
    
    hr_policies_needed: List[str] = Field(
        description="Essential HR policies to create"
    )
    
    compliance_requirements: List[str] = Field(
        description="Labor law compliance (PF, ESI, etc.)"
    )
    
    onboarding_checklist: Optional[List[str]] = Field(
        default=None, description="New hire onboarding steps"
    )


# =====================================================
# TECH & OPERATIONS AGENT
# =====================================================

class TechOpsResponse(BaseModel):
    """
    Response schema for the Tech & Operations Agent.
    """
    
    agent: str = "Tech & Ops Agent"
    
    recommended_tools: List[dict] = Field(
        description="Software/tools with purpose"
    )
    
    tech_stack: Optional[dict] = Field(
        default=None, description="Recommended technology stack"
    )
    
    process_automation: List[str] = Field(
        description="Processes to automate"
    )
    
    operational_workflows: List[dict] = Field(
        description="Key business workflows"
    )
    
    integration_requirements: Optional[List[str]] = Field(
        default=None, description="System integrations needed"
    )
    
    cost_estimates: Optional[dict] = Field(
        default=None, description="Tool/infra costs"
    )


# =====================================================
# COMPLIANCE & RISK AGENT
# =====================================================

class ComplianceRiskResponse(BaseModel):
    """
    Response schema for the Compliance & Risk Agent.
    """
    
    agent: str = "Compliance & Risk Agent"
    
    regulatory_requirements: List[dict] = Field(
        description="Applicable regulations with authority"
    )
    
    compliance_checklist: List[str] = Field(
        description="Steps to achieve compliance"
    )
    
    data_protection: Optional[dict] = Field(
        default=None, description="Data privacy requirements"
    )
    
    industry_specific_regulations: Optional[List[str]] = Field(
        default=None, description="Sector-specific rules"
    )
    
    risk_assessment: List[dict] = Field(
        description="Identified risks with severity"
    )
    
    mitigation_strategies: List[str] = Field(
        description="Risk mitigation approaches"
    )
    
    insurance_recommendations: Optional[List[str]] = Field(
        default=None, description="Insurance to consider"
    )
    
    disclaimer: str = Field(
        default="This is general guidance. Consult specialists for official compliance advice."
    )
